from datetime import datetime, timedelta
from database.db import DBManager

class SchedulerService:
    """
    Handles class scheduling, conflict detection, and fee calculation.
    """

    @staticmethod
    def check_conflict(teacher_id: int, date: str, start: str, end: str, exclude_class_id: int = None, check_global: bool = True) -> dict:
        """
        Checks if a time slot is occupied.

        Rules:
        1. A teacher cannot be in two places at once
        2. The STUDIO cannot handle overlapping classes (GLOBAL CHECK)
        3. No two teachers can have class at the same time

        Args:
            teacher_id: ID of teacher
            date: Date in YYYY-MM-DD format
            start: Start time in HH:MM format
            end: End time in HH:MM format
            exclude_class_id: Class ID to exclude from check (for updates)
            check_global: If True, checks ALL teachers. If False, only checks this teacher
        """

        # 1. Check teacher's own schedule
        query = """
            SELECT * FROM classes
            WHERE teacher_id = ?
            AND date = ?
            AND status != 'cancelled'
        """
        params = [teacher_id, date]

        if exclude_class_id:
            query += " AND id != ?"
            params.append(exclude_class_id)

        existing_classes = DBManager.fetch_all(query, tuple(params))

        req_start = datetime.strptime(start, "%H:%M")
        req_end = datetime.strptime(end, "%H:%M")

        for cls in existing_classes:
            exist_start = datetime.strptime(cls['start_time'], "%H:%M")
            exist_end = datetime.strptime(cls['end_time'], "%H:%M")

            # Overlap Logic: (StartA < EndB) and (EndA > StartB)
            if req_start < exist_end and req_end > exist_start:
                return {
                    "conflict": True,
                    "message": f"تۆ دەوامی هەیە لەم کاتەدا ({cls['start_time']} - {cls['end_time']})",
                    "conflicting_class": cls,
                    "conflict_type": "teacher"
                }

        # 2. GLOBAL CHECK - Check all other teachers
        if check_global:
            global_query = """
                SELECT c.*, t.name as teacher_name FROM classes c
                JOIN teachers t ON c.teacher_id = t.id
                WHERE c.date = ?
                AND c.status != 'cancelled'
                AND c.teacher_id != ?
            """
            global_params = [date, teacher_id]

            if exclude_class_id:
                global_query += " AND c.id != ?"
                global_params.append(exclude_class_id)

            all_classes = DBManager.fetch_all(global_query, tuple(global_params))

            for cls in all_classes:
                exist_start = datetime.strptime(cls['start_time'], "%H:%M")
                exist_end = datetime.strptime(cls['end_time'], "%H:%M")

                if req_start < exist_end and req_end > exist_start:
                    teacher_name = cls.get('teacher_name', 'مامۆستایەکی تر')
                    return {
                        "conflict": True,
                        "message": f"ببورە، {teacher_name} لەم کاتەدا وانەی هەیە ({cls['start_time']} - {cls['end_time']})",
                        "conflicting_class": cls,
                        "conflict_type": "global"
                    }

        return {"conflict": False, "message": "کاتەکە بەردەستە"}

    @staticmethod
    def calculate_fee(start: str, end: str, hourly_rate: int) -> tuple:
        """Calculates duration and fee."""
        t1 = datetime.strptime(start, "%H:%M")
        t2 = datetime.strptime(end, "%H:%M")
        
        duration_hours = (t2 - t1).total_seconds() / 3600
        total_fee = duration_hours * hourly_rate
        
        return round(duration_hours, 2), int(total_fee)

    @staticmethod
    def get_daily_schedule(date: str) -> list:
        """Fetches all classes for a specific date, ordered by time."""
        query = """
            SELECT c.*, t.name as teacher_name, t.photo_path, t.id as t_id
            FROM classes c
            JOIN teachers t ON c.teacher_id = t.id
            WHERE c.date = ? AND c.status != 'cancelled'
            ORDER BY c.start_time ASC
        """
        return DBManager.fetch_all(query, (date,))

    @staticmethod
    def get_available_slots(date: str, opening_hour: int = 8, closing_hour: int = 20) -> list:
        """
        وەرگرتنی کاتە بەتاڵەکان بۆ ڕۆژێکی دیاریکراو

        Returns:
            list: لیستی کاتە بەتاڵەکان بە فۆرماتی دیکشنەری
                  مثلا: [{'start': '08:00', 'end': '09:00'}, ...]
        """
        import config

        opening = config.OPENING_HOUR if hasattr(config, 'OPENING_HOUR') else opening_hour
        closing = config.CLOSING_HOUR if hasattr(config, 'CLOSING_HOUR') else closing_hour

        # وەرگرتنی هەموو وانەکانی ئەو ڕۆژە
        classes = SchedulerService.get_daily_schedule(date)

        # دروستکردنی لیستی کاتە گیراوەکان
        occupied_slots = []
        for cls in classes:
            start_time = datetime.strptime(cls['start_time'], "%H:%M")
            end_time = datetime.strptime(cls['end_time'], "%H:%M")
            occupied_slots.append((start_time, end_time))

        # دۆزینەوەی کاتە بەتاڵەکان
        available_slots = []
        current_time = datetime.strptime(f"{opening:02d}:00", "%H:%M")
        end_of_day = datetime.strptime(f"{closing:02d}:00", "%H:%M")

        while current_time < end_of_day:
            slot_end = current_time + timedelta(hours=1)

            # چەککردن ئایا ئەم سلۆتە بەتاڵە
            is_free = True
            for occ_start, occ_end in occupied_slots:
                # ئەگەر overlap هەبوو
                if current_time < occ_end and slot_end > occ_start:
                    is_free = False
                    break

            if is_free and slot_end <= end_of_day:
                available_slots.append({
                    'start': current_time.strftime("%H:%M"),
                    'end': slot_end.strftime("%H:%M")
                })

            current_time = slot_end

        return available_slots