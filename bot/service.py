"""
Telegram Bot Service - Refactored with Async AI & Robust Audio
"""

# IMPORTANT: config must be imported FIRST to configure FFmpeg
import config

import asyncio
import logging
import time
from pathlib import Path
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from services.async_ai_service import AsyncAIService, AIStatus
from services.ai_memory import AIMemorySystem
from utils.audio_utils import AudioConfig, AudioConverter, SafeFileCleanup

# Import Speech Libraries
try:
    import speech_recognition as sr
    HAS_SR = True
except ImportError:
    HAS_SR = False
    print("[Bot] speech_recognition not installed")

try:
    import edge_tts
    HAS_TTS = True
except ImportError:
    HAS_TTS = False
    print("[Bot] edge_tts not installed")

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /start command"""
    user = update.effective_user
    print(f"\n[Bot] New User Started: {user.first_name} ({user.id})")
    await update.message.reply_text(
        f"سڵاو {user.first_name}! \n"
        f"من زانام، یاریدەدەری ستۆدیۆی کوردستان.\n"
        f"فەرموو پرسیار بکە (نووسین یان دەنگ)."
    )


async def handle_text_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle text messages with streaming AI response"""
    user_input = update.message.text
    user_id = update.effective_user.id
    user_name = update.effective_user.first_name

    start_time = time.time()
    print(f"\n[Bot] Message from {user_name} ({user_id}): {user_input}")

    # React to message (Seen)
    try:
        await update.message.set_reaction(reaction="👀")
    except Exception:
        pass

    # Send initial "thinking" message
    thinking_msg = await update.message.reply_text("⏳ بیر دەکەمەوە...")

    # Start typing indicator
    await context.bot.send_chat_action(
        chat_id=update.effective_chat.id,
        action="typing"
    )

    # Get conversation history
    history = AIMemorySystem.get_recent_conversation(user_id, limit=6)

    # Stream AI response
    full_response = ""
    last_update_time = time.time()
    update_interval = 1.0  # Update message every 1 second

    try:
        async for chunk in AsyncAIService.ask_streaming(
            user_input,
            user_name,
            user_id,
            history
        ):
            full_response += chunk.content

            # Update message periodically to show progress
            current_time = time.time()
            if current_time - last_update_time >= update_interval and not chunk.is_final:
                try:
                    # Show typing indicator
                    display_text = full_response[:3900] + "..." if len(full_response) > 3900 else full_response + " ⏳"
                    await thinking_msg.edit_text(display_text)
                    last_update_time = current_time
                except Exception:
                    pass

            # Keep typing indicator active
            if not chunk.is_final:
                try:
                    await context.bot.send_chat_action(
                        chat_id=update.effective_chat.id,
                        action="typing"
                    )
                except Exception:
                    pass

    except Exception as e:
        logger.error(f"AI streaming error: {e}")
        full_response = "ببوورە، کێشەیەک ڕوویدا. تکایە دووبارە هەوڵ بدەرەوە."

    # Final response
    if not full_response or not full_response.strip():
        full_response = "ببوورە، وەڵامێکم دەست نەکەوت."

    # Log response
    duration = time.time() - start_time
    response_preview = full_response[:100] + "..." if len(full_response) > 100 else full_response
    print(f"[Bot] Response ({duration:.2f}s): {response_preview}")

    # Send final response
    try:
        # Telegram message limit is 4096 characters
        if len(full_response) > 4000:
            await thinking_msg.edit_text(full_response[:4000])
            # Send remaining as new message
            remaining = full_response[4000:]
            while remaining:
                chunk = remaining[:4000]
                remaining = remaining[4000:]
                await update.message.reply_text(chunk)
        else:
            await thinking_msg.edit_text(full_response)
    except Exception as e:
        logger.error(f"Failed to edit message: {e}")
        try:
            await update.message.reply_text(full_response[:4000])
        except Exception:
            pass


async def handle_voice_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle voice messages with robust audio processing"""

    # Check dependencies
    if not HAS_SR:
        await update.message.reply_text("speech_recognition پاکێجی نییە.")
        return

    if not HAS_TTS:
        await update.message.reply_text("edge_tts پاکێجی نییە.")
        return

    if not AudioConfig.is_available():
        await update.message.reply_text(
            "FFmpeg نەدۆزرایەوە. تکایە FFmpeg دابەزێنە و لە فۆڵدەری bin دایبنێ."
        )
        return

    user_id = update.effective_user.id
    user_name = update.effective_user.first_name

    start_time = time.time()
    print(f"\n[Bot] Voice message from {user_name} ({user_id})")

    # React to message
    try:
        await update.message.set_reaction(reaction="👀")
    except Exception:
        pass

    # Send thinking message
    thinking_msg = await update.message.reply_text("⏳ دەنگەکەت دەگەیەنم...")

    # Set up file paths
    ogg_path = config.TEMP_DIR / f"voice_{user_id}_{int(time.time())}.ogg"
    wav_path = config.TEMP_DIR / f"voice_{user_id}_{int(time.time())}.wav"
    mp3_path = config.TEMP_DIR / f"response_{user_id}_{int(time.time())}.mp3"

    try:
        # 1. Download voice file
        await context.bot.send_chat_action(
            chat_id=update.effective_chat.id,
            action="record_audio"
        )

        voice_file = await context.bot.get_file(update.message.voice.file_id)
        await voice_file.download_to_drive(ogg_path)

        # 2. Convert OGG to WAV
        await thinking_msg.edit_text("⏳ دەنگەکە دەگۆڕم...")

        # Try pydub first, then direct ffmpeg
        success, error = AudioConverter.ogg_to_wav(ogg_path, wav_path)
        if not success:
            # Fallback to direct FFmpeg
            success, error = AudioConverter.convert_with_ffmpeg_direct(ogg_path, wav_path, "wav")

        if not success:
            print(f"[Bot] Audio conversion failed: {error}")
            await thinking_msg.edit_text(f"کێشە لە گۆڕینی دەنگ: {error[:100]}")
            return

        # 3. Speech to Text
        await thinking_msg.edit_text("⏳ گوێ دەگرم...")

        recognizer = sr.Recognizer()
        text_input = ""

        with sr.AudioFile(str(wav_path)) as source:
            audio_data = recognizer.record(source)
            try:
                # Try Kurdish (Arabic-based) recognition
                text_input = recognizer.recognize_google(audio_data, language="ar-IQ")
                print(f"[Bot] Heard: {text_input}")
            except sr.UnknownValueError:
                await thinking_msg.edit_text("نەمتوانی لە دەنگەکە تێبگەم. تکایە ڕوونتر قسە بکە.")
                return
            except sr.RequestError as e:
                await thinking_msg.edit_text("کێشە لە خزمەتگوزاری گوگڵ.")
                return

        if not text_input:
            await thinking_msg.edit_text("دەنگی تۆمارکراو بەتاڵ بوو.")
            return

        # 4. AI Processing
        await thinking_msg.edit_text("⏳ بیر دەکەمەوە...")
        await context.bot.send_chat_action(
            chat_id=update.effective_chat.id,
            action="typing"
        )

        history = AIMemorySystem.get_recent_conversation(user_id, limit=6)

        ai_response = ""
        async for chunk in AsyncAIService.ask_streaming(
            text_input,
            user_name,
            user_id,
            history
        ):
            ai_response += chunk.content

        if not ai_response:
            ai_response = "تێنەگەیشتم."

        # 5. Text to Speech
        await thinking_msg.edit_text("⏳ دەنگ دروست دەکەم...")

        communicate = edge_tts.Communicate(ai_response, "ckb-IQ-BawarNeural")
        await communicate.save(str(mp3_path))

        # Log response
        duration = time.time() - start_time
        print(f"[Bot] Voice response ({duration:.2f}s): {ai_response[:100]}...")

        # 6. Send voice response
        await thinking_msg.delete()

        # Truncate caption to Telegram limit (1024 chars)
        caption = ai_response[:1000] + "..." if len(ai_response) > 1000 else ai_response

        await update.message.reply_voice(
            voice=mp3_path,
            caption=caption
        )

    except Exception as e:
        logger.error(f"Voice processing error: {e}")
        try:
            await thinking_msg.edit_text("هەڵەیەک ڕوویدا لە پڕۆسەی دەنگ.")
        except Exception:
            pass

    finally:
        # Schedule safe cleanup (deferred to avoid file locks)
        SafeFileCleanup.schedule_deletion(ogg_path, delay_seconds=2.0)
        SafeFileCleanup.schedule_deletion(wav_path, delay_seconds=2.0)
        SafeFileCleanup.schedule_deletion(mp3_path, delay_seconds=5.0)


async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE):
    """Handle errors"""
    logger.error(f"Exception while handling an update: {context.error}")


def run_bot(token: str, queue=None):
    """Run the Telegram bot"""

    # Initialize audio config
    AudioConfig.initialize()

    # Build application
    application = Application.builder().token(token).build()

    # Add handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text_message))
    application.add_handler(MessageHandler(filters.VOICE, handle_voice_message))

    # Error handler
    application.add_error_handler(error_handler)

    print("[Bot] Telegram Bot is starting...")
    application.run_polling(drop_pending_updates=True)


def run_bot_process(token: str, queue=None):
    """Entry point for multiprocessing"""
    run_bot(token, queue)
