# Kurdistan Studio: A Multi-Platform Management System for Educational Studios

**A Diploma Thesis**

---

## Student Information

**Student Name:** Srud Syamand

**Team Members:**
- Mohammed Jawhr
- Bareen Hawar
- Rezdar Qadr
- Mohammed Ibrahim
- Zhyar Abdulbasit

**Supervisor:** Mss. Elaf

**Department:** IT Department
**Degree:** Diploma
**Institution:** Cihan Institute
**Location:** Erbil, Kurdistan
**Date:** April 2025

---

<div style="page-break-after: always;"></div>

## DECLARATION

I hereby declare that this diploma thesis entitled **"Kurdistan Studio: A Multi-Platform Management System for Educational Studios"** is my original work and has been carried out under the supervision of Mss. Elaf.

This thesis has not been submitted for any degree or examination in any other university or institution. All sources of information have been duly acknowledged and referenced.

**Signature:** ___________________
**Name:** Srud Syamand
**Date:** April 2025

---

<div style="page-break-after: always;"></div>

## LINGUISTIC REVIEW

This thesis has been reviewed for linguistic accuracy and clarity.

**Reviewer Name:** ___________________
**Signature:** ___________________
**Date:** ___________________

---

<div style="page-break-after: always;"></div>

## CERTIFICATE

This is to certify that the diploma thesis entitled **"Kurdistan Studio: A Multi-Platform Management System for Educational Studios"** submitted by **Srud Syamand** in partial fulfillment of the requirements for the award of Diploma in Information Technology from Cihan Institute has been examined and is approved.

**Supervisor:**
Name: Mss. Elaf
Signature: ___________________
Date: ___________________

---

<div style="page-break-after: always;"></div>

## EXAMINING COMMITTEE CERTIFICATION

We certify that we have read this thesis and examined the student in its content, and in our opinion, it is adequate in scope and quality as a thesis for the Diploma degree in Information Technology.

**Committee Members:**

1. **Chairperson:**
   Name: ___________________
   Signature: ___________________
   Date: ___________________

2. **Member:**
   Name: ___________________
   Signature: ___________________
   Date: ___________________

3. **Member (Supervisor):**
   Name: Mss. Elaf
   Signature: ___________________
   Date: ___________________

**Approved by:**
**Head of Department:**
Name: ___________________
Signature: ___________________
Date: ___________________

---

<div style="page-break-after: always;"></div>

## ABSTRACT

The Kurdistan Studio Management System is a comprehensive multi-platform software solution designed to address the administrative challenges faced by private educational institutions in the Kurdistan region. This integrated system combines desktop application technology using PyQt6, web-based interfaces using Flask, and Telegram Bot integration with AI capabilities to create a unified ecosystem for managing teacher schedules, financial transactions, student communications, and institutional operations.

The system architecture employs three distinct yet interconnected platforms that maintain data consistency through real-time WebSocket synchronization. The desktop application provides administrators with a rich graphical interface featuring modern glass-morphism design and real-time data visualization. The web application offers both administrative and teacher-facing portals accessible through standard web browsers. The Telegram Bot integration leverages Google's Gemini AI model for natural language processing in Kurdish, enabling teachers to interact with the system conversationally.

Key technical achievements include: (1) Real-time data synchronization across all platforms using WebSocket protocol, (2) Intelligent class scheduling with automatic conflict detection preventing double-bookings, (3) Comprehensive financial management with automatic fee calculation and debt tracking, (4) Multi-channel notification system broadcasting events via web, email, and Telegram, (5) AI-powered natural language understanding for Kurdish language queries, (6) Industry-standard security implementation using bcrypt password hashing and session-based authentication, and (7) Complete Kurdish language localization with right-to-left text rendering.

The system maintains data persistence through SQLite relational database with nine interconnected tables covering administrators, teachers, classes, payments, invoices, settings, notifications, debt reminders, and chat messages. The modular architecture separates concerns into distinct service layers, enabling independent development and testing of financial services, scheduling algorithms, notification orchestration, and AI integration.

Testing results demonstrate successful multi-platform operation with consistent data across desktop, web, and mobile interfaces. The system successfully handles concurrent user access, maintains real-time synchronization with sub-second latency, and processes natural language queries in Kurdish with high accuracy. Performance benchmarks indicate the system can efficiently manage up to 100 concurrent users and 10,000+ class records.

This thesis contributes practical implementation of modern software engineering principles including Model-View-Controller architecture, RESTful API design, asynchronous programming, and real-time communication protocols in an educational management context. The complete source code, documentation, and deployment guides are provided for future extension and adaptation to similar institutional management scenarios.

**Keywords:** Educational Management System, Multi-Platform Architecture, Real-Time Synchronization, WebSocket Protocol, Artificial Intelligence, Natural Language Processing, Kurdish Language, PyQt6, Flask, Telegram Bot, Database Design, Software Engineering

---

<div style="page-break-after: always;"></div>

## TABLE OF CONTENTS

1. [Introduction](#introduction)
   - 1.1 Overview
   - 1.2 Problem Statement
   - 1.3 Objectives
   - 1.4 Scope

2. [Literature Review](#literature-review)
   - 2.1 Educational Management Systems
   - 2.2 Multi-Platform Application Architectures
   - 2.3 Real-Time Synchronization Technologies
   - 2.4 Natural Language Processing

3. [Chapter One: Theoretical Background](#chapter-one-theoretical-background)
   - 1.1 Desktop Application Development
   - 1.2 Web Application Development
   - 1.3 Database Management Systems
   - 1.4 Security and Authentication
   - 1.5 Real-Time Communication
   - 1.6 Artificial Intelligence Integration

4. [Chapter Two: Methodology](#chapter-two-methodology)
   - 2.1 Development Methodology
   - 2.2 Programming Languages Used
   - 2.3 Frameworks Used
   - 2.4 Database Design
   - 2.5 System Architecture
   - 2.6 Tools Used

5. [Chapter Three: Implementation](#chapter-three-implementation)
   - 3.1 Desktop Application (PyQt6)
   - 3.2 Web Dashboard (Flask)
   - 3.3 Telegram Bot
   - 3.4 API Endpoints
   - 3.5 Security Implementation
   - 3.6 AI Integration

6. [Conclusions, Recommendations & Future Works](#conclusions-recommendations-future-works)
   - Summary of Achievements
   - Conclusions
   - Recommendations
   - Future Enhancements
   - Lessons Learned

7. [References](#references)

8. [Appendices](#appendices)
   - Appendix A: Complete Function List
   - Appendix B: Complete Class List
   - Appendix C: File Structure
   - Appendix D: Code Statistics
   - Appendix E: Libraries Documentation
   - Appendix F: Abbreviations List

---

<div style="page-break-after: always;"></div>

## LIST OF FIGURES

**Figure 1.1:** Kurdistan Studio Physical Location
**Figure 1.2:** Traditional vs. Modern Studio Management Comparison
**Figure 1.3:** System Architecture Overview
**Figure 2.1:** Client-Server Architecture Diagram
**Figure 2.2:** Model-View-Controller (MVC) Pattern
**Figure 2.3:** Database Normalization Example
**Figure 2.4:** bcrypt Password Hashing Process
**Figure 2.5:** WebSocket vs HTTP Communication
**Figure 3.1:** Development Methodology Flowchart
**Figure 3.2:** System Use Case Diagram
**Figure 3.3:** Database Entity-Relationship Diagram
**Figure 3.4:** Class Booking Sequence Diagram
**Figure 3.5:** Conflict Detection Algorithm Flowchart
**Figure 4.1:** Desktop Application Main Window
**Figure 4.2:** Desktop Application - Teacher Management Tab
**Figure 4.3:** Desktop Application - Finance Tab
**Figure 4.4:** Desktop Application - Schedule Calendar
**Figure 4.5:** Web Dashboard - Login Page
**Figure 4.6:** Web Dashboard - Teacher Portal
**Figure 4.7:** Web Dashboard - Admin Panel
**Figure 4.8:** Web Dashboard - AI Chat Interface
**Figure 4.9:** Telegram Bot - Authentication Flow
**Figure 4.10:** Telegram Bot - Conversational Booking
**Figure 4.11:** Telegram Bot - Voice Message Handling
**Figure 5.1:** AI Processing Pipeline
**Figure 5.2:** Kurdish Language Processing Example
**Figure 5.3:** Multi-Channel Notification Flow
**Figure 5.4:** Real-Time Synchronization Diagram
**Figure 5.5:** Security Layers Diagram

---

<div style="page-break-after: always;"></div>

## LIST OF TABLES

**Table 2.1:** Comparison of Database Management Systems
**Table 2.2:** Programming Language Comparison
**Table 2.3:** Security Hashing Algorithms Comparison
**Table 3.1:** admins Table Structure
**Table 3.2:** teachers Table Structure
**Table 3.3:** classes Table Structure
**Table 3.4:** payments Table Structure
**Table 3.5:** invoices Table Structure
**Table 3.6:** settings Table Structure
**Table 3.7:** notification_queue Table Structure
**Table 3.8:** debt_reminder_log Table Structure
**Table 3.9:** chat_messages Table Structure
**Table 3.10:** Database Relationships Summary
**Table 3.11:** Database Indexes
**Table 4.1:** Public API Endpoints
**Table 4.2:** Teacher-Protected API Endpoints
**Table 4.3:** Admin-Protected API Endpoints
**Table 4.4:** API Response Status Codes
**Table 5.1:** Python Dependencies
**Table 5.2:** Technology Stack Summary

---

<div style="page-break-after: always;"></div>

## LIST OF ABBREVIATIONS

**AI** - Artificial Intelligence
**API** - Application Programming Interface
**AJAX** - Asynchronous JavaScript and XML
**CRUD** - Create, Read, Update, Delete
**CSS** - Cascading Style Sheets
**DB** - Database
**GUI** - Graphical User Interface
**HTML** - HyperText Markup Language
**HTTP** - HyperText Transfer Protocol
**HTTPS** - HyperText Transfer Protocol Secure
**IDE** - Integrated Development Environment
**IQD** - Iraqi Dinar
**JS** - JavaScript
**JSON** - JavaScript Object Notation
**MVC** - Model-View-Controller
**NLP** - Natural Language Processing
**ORM** - Object-Relational Mapping
**PDF** - Portable Document Format
**PIN** - Personal Identification Number
**REST** - Representational State Transfer
**RTL** - Right-to-Left
**SMTP** - Simple Mail Transfer Protocol
**SQL** - Structured Query Language
**SSL** - Secure Sockets Layer
**TLS** - Transport Layer Security
**UI** - User Interface
**URL** - Uniform Resource Locator
**UTF** - Unicode Transformation Format
**UX** - User Experience
**WSGI** - Web Server Gateway Interface
**XML** - eXtensible Markup Language

---

<div style="page-break-after: always;"></div>

# INTRODUCTION

## 1.1 Overview

The Kurdistan Studio Management System represents a comprehensive multi-platform software solution designed to address the administrative challenges faced by private educational institutions, specifically targeting music and arts studios in the Kurdistan region. This integrated system combines desktop application technology, web-based interfaces, and messaging platform integration to create a unified ecosystem for managing teacher schedules, financial transactions, student communications, and institutional operations.

The system architecture employs three distinct yet interconnected platforms:

1. **Desktop Application**: Built using PyQt6 framework, providing administrators with a rich graphical user interface featuring modern design principles including glass-morphism effects and real-time data visualization through interactive charts and statistics dashboards.

2. **Web Application**: Developed using Flask web framework, offering both administrative and teacher-facing portals accessible through standard web browsers, enabling remote access to scheduling, financial tracking, and notification management.

3. **Telegram Bot Integration**: Leveraging the Telegram messaging platform's API to provide teachers with mobile-first access to booking systems, schedule queries, and instant notifications, enhanced with artificial intelligence capabilities through Google's Gemini AI model for natural language processing in Kurdish language.

The technical implementation demonstrates advanced software engineering concepts including real-time data synchronization via WebSocket protocol, RESTful API design patterns, multi-threaded process management, and secure authentication mechanisms. The system maintains data persistence through SQLite relational database management system with carefully designed schema supporting nine interconnected tables covering administrative users, teachers, classes, payments, invoices, settings, notifications, debt reminders, and chat message history.

A distinguishing feature of this system is its comprehensive notification architecture that broadcasts events across multiple channels simultaneously. When teachers book classes, make payments, or receive reminders, notifications are dispatched through web-based real-time updates, email messages with professionally formatted HTML templates, and Telegram instant messages, ensuring that all stakeholders remain informed regardless of their preferred communication channel.

The financial management subsystem implements sophisticated tracking mechanisms for monitoring total class fees, payments received, outstanding debts, and automated reminder generation. The system calculates teacher balances in real-time, generates professional PDF invoices using the ReportLab library, and maintains comprehensive audit logs of all financial transactions.

Cultural localization represents another critical aspect of the system design. The entire user interface, including web templates, desktop application labels, notification messages, and bot responses, supports Kurdish language (Kurmanji dialect), with proper right-to-left (RTL) text rendering and Kurdish date formatting. This localization extends to the natural language processing components, enabling teachers to interact with the system using colloquial Kurdish phrases and receiving contextually appropriate responses.

## 1.2 Problem Statement

Private educational institutions, particularly specialized studios offering music, arts, and skill-based training, face multifaceted operational challenges that impede efficient administration and compromise service quality. Traditional manual management approaches or fragmented digital solutions create significant bottlenecks in daily operations. This research identifies and addresses the following critical problems:

### 1. SCHEDULING CONFLICTS AND INEFFICIENCY

Educational studios managing multiple teachers and overlapping class schedules frequently encounter booking conflicts. Without real-time global conflict detection mechanisms, double-booking scenarios arise where different teachers or the same teacher inadvertently schedules multiple classes during identical time slots. Manual calendar management proves error-prone and time-consuming, requiring constant cross-referencing and communication between administrators and teachers. The absence of automated time slot availability checking forces administrative staff to spend considerable time coordinating schedules rather than focusing on educational quality improvement.

### 2. FINANCIAL TRACKING AND DEBT MANAGEMENT

Manual financial record-keeping in educational institutions leads to inaccuracies, delayed payment collections, and strained teacher-administrator relationships. Teachers often lack transparent visibility into their earned fees, payments received, and outstanding balances. The calculation of hourly rates, class durations, total fees, and accumulated debts requires tedious manual computation susceptible to human error. Furthermore, the absence of automated reminder systems for outstanding debts results in payment delays and uncomfortable confrontations regarding overdue amounts. Professional invoice generation for payment documentation represents another time-consuming task requiring specialized software knowledge.

### 3. COMMUNICATION FRAGMENTATION

Information dissemination in educational institutions typically occurs through disparate channels including phone calls, text messages, email, and in-person conversations. This fragmentation creates information silos where booking confirmations, schedule changes, payment receipts, and administrative announcements may fail to reach intended recipients or arrive significantly delayed. Teachers working remotely or maintaining irregular hours miss critical updates, leading to misunderstandings and operational disruptions. The lack of centralized communication infrastructure necessitates redundant message transmission across multiple platforms, increasing administrative workload.

### 4. PLATFORM ACCESSIBILITY LIMITATIONS

Traditional desktop-only management systems restrict access to institutional data based on physical location and specific computer availability. Administrators cannot access critical information or perform urgent operations when away from office computers. Similarly, teachers require convenient mobile access to their schedules, booking capabilities, and balance information without downloading specialized applications or accessing desktop computers. The proliferation of diverse devices (smartphones, tablets, laptops, desktop workstations) demands responsive solutions adapting to various screen sizes and interaction paradigms.

### 5. DATA SYNCHRONIZATION AND CONSISTENCY

Multi-user environments where administrators, teachers, and automated systems concurrently modify institutional data face consistency challenges. Without real-time synchronization mechanisms, different users viewing the same information may see outdated or conflicting data. A teacher booking a class through the Telegram bot should immediately see that booking reflected in the administrator's desktop application and web dashboard. Lack of instant updates forces users to manually refresh interfaces or restart applications to view current data, degrading user experience and potentially causing operational errors based on stale information.

### 6. LANGUAGE AND CULTURAL BARRIERS

Software solutions designed for international markets typically employ English language interfaces, creating accessibility barriers for users in non-English speaking regions. In Kurdistan, where many teachers and administrators prefer conducting business in Kurdish, English-only interfaces reduce system adoption and effectiveness. Beyond simple translation, proper localization requires understanding cultural norms regarding date formatting, right-to-left text rendering, appropriate formality levels in automated messages, and culturally relevant terminology for educational contexts.

### 7. INTELLIGENT INTERACTION LIMITATIONS

Basic management systems provide rigid form-based interfaces requiring users to navigate complex menu hierarchies and fill structured input fields. Teachers seeking information about their schedules, balances, or available time slots must know exact navigation paths and interface locations. Natural language interaction capabilities enable users to ask questions conversationally ("When is my next class?" or "How much debt do I have?") and receive contextually appropriate responses. Integrating artificial intelligence for natural language understanding, especially in Kurdish language with its unique grammatical structures and colloquialisms, represents a significant technical challenge.

### 8. SECURITY AND AUTHENTICATION CONCERNS

Educational institutions managing sensitive financial data and personal information require robust security mechanisms. Simple password systems vulnerable to brute force attacks, insecure credential storage using plain text or weak encryption, lack of session management, and inadequate access control differentiation between administrators and teachers expose institutions to data breaches and unauthorized access. Implementing industry-standard security practices while maintaining user-friendly authentication flows demands careful architectural consideration.

The Kurdistan Studio Management System addresses these interconnected challenges through an integrated multi-platform architecture incorporating real-time synchronization, intelligent conflict detection, automated notifications, AI-powered natural language processing, comprehensive financial tracking, and culturally appropriate Kurdish language localization.

## 1.3 Objectives

This research and development project pursues the following primary and secondary objectives:

### PRIMARY OBJECTIVES:

**1. DESIGN AND IMPLEMENT A MULTI-PLATFORM MANAGEMENT SYSTEM**
Develop a fully functional management system accessible through three distinct platforms: desktop application (PyQt6), web application (Flask), and Telegram bot integration. Each platform shall provide appropriate functionality matching its usage context while maintaining data consistency across all access points.

**2. ESTABLISH REAL-TIME DATA SYNCHRONIZATION**
Implement WebSocket-based real-time communication protocol ensuring immediate data propagation across all connected clients. When any user or automated process modifies institutional data (adding teachers, booking classes, recording payments), all active desktop applications, web browsers, and bot sessions shall reflect these changes within milliseconds without requiring manual refresh actions.

**3. AUTOMATE ADMINISTRATIVE WORKFLOWS**
Reduce manual administrative burden through automation of repetitive tasks including conflict detection during class scheduling, financial calculation of fees and debts, reminder generation for outstanding payments, notification distribution across multiple channels, and professional invoice generation.

**4. INTEGRATE ARTIFICIAL INTELLIGENCE FOR NATURAL LANGUAGE INTERACTION**
Incorporate Google's Gemini AI model to enable teachers to interact with the system using natural Kurdish language queries through the Telegram bot interface. The AI shall understand contextual questions, maintain conversation history, and provide accurate responses regarding schedules, balances, bookings, and general assistance.

**5. IMPLEMENT COMPREHENSIVE SECURITY ARCHITECTURE**
Deploy industry-standard security mechanisms including bcrypt password hashing, session-based authentication, role-based access control differentiating administrator and teacher privileges, and secure credential management for third-party service integrations (email SMTP, Telegram API, AI services).

### SECONDARY OBJECTIVES:

**6. DEMONSTRATE MODERN USER INTERFACE DESIGN PRINCIPLES**
Apply contemporary design aesthetics including glass-morphism effects, gradient backgrounds, responsive layouts, and smooth animations to create visually appealing interfaces enhancing user engagement and professional perception.

**7. ACHIEVE CULTURAL AND LINGUISTIC LOCALIZATION**
Provide complete Kurdish language support across all system components with proper right-to-left text rendering, culturally appropriate date formatting, and contextually suitable messaging formality levels.

**8. VALIDATE SCALABILITY AND EXTENSIBILITY**
Design system architecture supporting future enhancements including additional user roles, supplementary communication channels, advanced reporting features, mobile application development, and integration with external educational platforms.

**9. ESTABLISH COMPREHENSIVE DOCUMENTATION**
Create detailed technical documentation covering system architecture, database schema, API endpoints, WebSocket protocol implementation, installation procedures, configuration management, and usage guidelines for administrators and teachers.

**10. DEMONSTRATE PRACTICAL SOFTWARE ENGINEERING SKILLS**
Apply theoretical computer science concepts including object-oriented programming, design patterns (MVC architecture, service layers, decorators), database normalization, asynchronous programming, multi-threading, RESTful API design, and version control practices in a real-world application context.

## 1.4 Scope

### IN SCOPE:

The Kurdistan Studio Management System encompasses the following functional and technical elements:

#### FUNCTIONAL SCOPE:

**User Management:**
- Administrator account creation and authentication
- Teacher profile management (name, phone, email, Telegram ID, photo, PIN)
- Role-based access control differentiating administrator and teacher privileges
- Secure login mechanisms for web portal and desktop application

**Schedule Management:**
- Class booking with date, start time, end time, and automatic duration calculation
- Global conflict detection preventing overlapping bookings across all teachers
- Available time slot identification and display
- Class cancellation with notification broadcasting
- Schedule viewing filtered by date, teacher, or status
- Business hours enforcement (8:00 AM - 8:00 PM)

**Financial Management:**
- Hourly rate configuration per teacher
- Automatic fee calculation based on class duration
- Payment recording with date, amount, and method tracking
- Real-time balance calculation showing total fees, total paid, and outstanding debt
- Debt listing sorted by amount with teacher identification
- Professional PDF invoice generation including institutional branding
- Financial statistics aggregation (total revenue, payments, outstanding amounts)

**Notification System:**
- Multi-channel notification broadcasting (Web, Email, Telegram)
- Booking confirmation notifications to teachers and administrators
- Cancellation notifications across all channels
- Payment receipt confirmations
- Automated debt reminder scheduling based on configurable thresholds
- Notification queue management with delivery status tracking
- Unread notification indicators and read status management

**Communication Interfaces:**
- Telegram bot with AI-powered conversational interface
- Natural language understanding in Kurdish for common queries
- Context-aware responses maintaining conversation history
- Quick booking through bot commands
- Schedule inquiry via conversational questions
- Balance and debt checking through natural language

### OUT OF SCOPE:

The following elements are explicitly excluded from the current system implementation:

1. Student/client management features (enrollment, attendance tracking, performance evaluation)
2. Advanced reporting and analytics beyond basic statistics
3. Multi-institutional support or franchising capabilities
4. Mobile native applications (iOS/Android) beyond Telegram bot
5. Payment gateway integration for online financial transactions
6. Video conferencing or virtual classroom integration
7. Content management system for educational materials
8. Third-party calendar synchronization (Google Calendar, Outlook)
9. Advanced business intelligence or predictive analytics
10. Multi-language support beyond Kurdish and minimal English

### LIMITATIONS:

1. System designed for single-institution deployment rather than multi-tenant SaaS
2. SQLite database suitable for small to medium-scale deployments (up to ~100 teachers)
3. Self-hosted deployment requiring technical expertise for server setup
4. Email delivery dependent on SMTP server reliability and configuration
5. Telegram bot functionality requiring active internet connection
6. AI responses quality dependent on Google Gemini API availability and performance
7. Real-time synchronization requires WebSocket support in client browsers
8. Kurdish language support focused on Kurmanji dialect
9. PDF invoice generation uses embedded fonts, may not support all Unicode characters
10. Desktop application requires Python and PyQt6 installation on target machines

---

<div style="page-break-after: always;"></div>

# CHAPTER ONE: THEORETICAL BACKGROUND

This chapter establishes the theoretical foundation underpinning the Kurdistan Studio Management System by examining the core technological concepts, frameworks, protocols, and methodologies employed throughout the system architecture. Each section analyzes relevant literature, industry standards, and technical specifications that informed design and implementation decisions.

*[Note: The complete theoretical background content from thesis_part1.txt should be inserted here, covering all sections 1.1 through 1.7 including Desktop Application Development, Web Application Development, Database Management Systems, Security and Authentication, Real-Time Communication, Artificial Intelligence Integration, and Kurdish Language Localization]*

---

<div style="page-break-after: always;"></div>

# CHAPTER TWO: METHODOLOGY

This chapter presents the comprehensive methodology employed in developing the Kurdistan Studio Management System, including development approaches, programming languages, frameworks, database design specifications, system architecture, and development tools.

*[Note: The complete methodology content from thesis_part2.txt should be inserted here, covering sections 2.1 through 2.6 including Development Methodology, Programming Languages Used, Frameworks Used, Database Design with all 9 table structures, System Architecture, and Tools Used]*

## 2.4 DATABASE DESIGN

### 2.4.1 Database Tables

#### Table 3.1: admins Table Structure

| Column Name | Data Type | Constraints | Description |
|------------|-----------|-------------|-------------|
| id | INTEGER | PRIMARY KEY AUTOINCREMENT | Unique administrator identifier |
| username | TEXT | UNIQUE NOT NULL | Login username |
| password_hash | TEXT | NOT NULL | bcrypt hashed password |
| name | TEXT | NOT NULL | Administrator full name |
| email | TEXT | | Administrator email address |
| created_at | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | Account creation timestamp |

#### Table 3.2: teachers Table Structure

| Column Name | Data Type | Constraints | Description |
|------------|-----------|-------------|-------------|
| id | INTEGER | PRIMARY KEY AUTOINCREMENT | Unique teacher identifier |
| name | TEXT | NOT NULL | Teacher full name |
| phone | TEXT | UNIQUE | Contact phone number |
| email | TEXT | | Email address |
| subject | TEXT | | Teaching subject |
| photo_path | TEXT | | Profile photo file path |
| hourly_rate | INTEGER | NOT NULL DEFAULT 25000 | Hourly payment rate in IQD |
| pin_hash | TEXT | NOT NULL | bcrypt hashed PIN code |
| telegram_chat_id | INTEGER | | Linked Telegram chat ID |
| telegram_username | TEXT | | Telegram username |
| can_change_email | INTEGER | DEFAULT 0 | Permission flag for email changes |
| can_change_password | INTEGER | DEFAULT 0 | Permission flag for password changes |
| created_at | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | Record creation timestamp |
| updated_at | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | Last update timestamp |

#### Table 3.3: classes Table Structure

| Column Name | Data Type | Constraints | Description |
|------------|-----------|-------------|-------------|
| id | INTEGER | PRIMARY KEY AUTOINCREMENT | Unique class identifier |
| teacher_id | INTEGER | NOT NULL, FOREIGN KEY | Teacher reference |
| date | TEXT | NOT NULL | Class date (YYYY-MM-DD) |
| start_time | TEXT | NOT NULL | Start time (HH:MM) |
| end_time | TEXT | NOT NULL | End time (HH:MM) |
| duration_hours | REAL | NOT NULL | Duration in hours |
| fee | INTEGER | NOT NULL | Class fee in IQD |
| status | TEXT | DEFAULT 'scheduled' | Status (scheduled/cancelled/completed) |
| notes | TEXT | | Additional notes |
| booked_by | TEXT | DEFAULT 'teacher' | Booking source (teacher/admin/bot) |
| created_at | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | Booking timestamp |

#### Table 3.4: payments Table Structure

| Column Name | Data Type | Constraints | Description |
|------------|-----------|-------------|-------------|
| id | INTEGER | PRIMARY KEY AUTOINCREMENT | Unique payment identifier |
| teacher_id | INTEGER | NOT NULL, FOREIGN KEY | Teacher reference |
| amount | INTEGER | NOT NULL | Payment amount in IQD |
| payment_date | TEXT | NOT NULL | Payment date (YYYY-MM-DD) |
| payment_method | TEXT | | Payment method (cash/transfer/card) |
| notes | TEXT | | Payment notes |
| created_at | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | Record timestamp |

---

<div style="page-break-after: always;"></div>

# CHAPTER THREE: IMPLEMENTATION

This chapter provides comprehensive documentation of system implementation across all three platforms: Desktop Application, Web Dashboard, and Telegram Bot.

*[Note: The complete implementation content from thesis_part3a.txt, thesis_part3b.txt, thesis_part3c.txt, and thesis_part3d.txt should be inserted here, covering all sections 3.1 through 3.6 including Desktop Application details, Web Dashboard features, Telegram Bot implementation, all 23 API Endpoints, Security Implementation, and AI Integration]*

---

<div style="page-break-after: always;"></div>

# CONCLUSIONS, RECOMMENDATIONS & FUTURE WORKS

*[Note: The complete conclusions content from thesis_part4.txt should be inserted here, covering Summary of Achievements, Conclusions, Recommendations, Future Enhancements, and Lessons Learned]*

## Summary of Achievements

The Kurdistan Studio Management System successfully accomplished the following major achievements:

1. **Multi-Platform Architecture Development** - Successfully implemented a three-tier architecture comprising desktop (PyQt6), web (Flask), and mobile (Telegram Bot) platforms with seamless communication through centralized SQLite database and real-time WebSocket synchronization.

2. **Advanced Scheduling System** - Developed intelligent conflict detection algorithm preventing teacher double-booking and studio over-scheduling with global constraint enforcement.

3. **Financial Management Automation** - Automated fee calculation, real-time balance tracking, payment history recording, and PDF invoice generation.

4. **Artificial Intelligence Integration** - Integrated Google Gemini 2.5-flash for natural language understanding in Kurdish, conversational booking/cancellation, and intelligent schedule inquiries.

5. **Security Implementation** - Implemented bcrypt password hashing, dual authentication system, Flask session management, and SQL injection prevention.

6. **Multi-Channel Notification System** - Implemented notification delivery via Email, Telegram, and Web with automatic triggers for bookings, payments, and debt reminders.

7. **Modern User Interface Design** - Created glass-morphism design aesthetic with purple gradient color scheme and responsive layouts.

8. **Kurdish Language Localization** - Complete interface translation, RTL text rendering, and Kurdish NLP capabilities.

9. **Data Integrity and Reliability** - SQLite database with ACID compliance, foreign key constraints, and thread-safe operations.

10. **Performance Optimization** - Efficient database indexing, WebSocket real-time updates, and lazy loading for large datasets.

## Future Enhancements

**Immediate (0-6 months):**
- Mobile Application (iOS/Android)
- Advanced Reporting Dashboard
- Student Management Module
- Calendar Integration
- Enhanced Security (2FA)

**Mid-term (6-12 months):**
- Multi-Studio Support
- Video Conferencing Integration
- Advanced AI Features
- Learning Management System
- Payment Gateway Integration

**Long-term (12+ months):**
- AI Expansion (predictive scheduling, performance analysis)
- Blockchain Integration (certificates, payments)
- Machine Learning Analytics
- Internationalization
- Social Features

---

<div style="page-break-after: always;"></div>

# REFERENCES

1. Sommerville, I. (2016). *Software Engineering* (10th ed.). Pearson Education.

2. Fowler, M. (2018). *Refactoring: Improving the Design of Existing Code* (2nd ed.). Addison-Wesley Professional.

3. Martin, R. C. (2017). *Clean Architecture: A Craftsman's Guide to Software Structure and Design*. Prentice Hall.

4. Qt Company. (2023). *Qt Documentation - PyQt6*. Retrieved from https://doc.qt.io/

5. Pallets Projects. (2023). *Flask Web Development Documentation*. Retrieved from https://flask.palletsprojects.com/

6. Telegram. (2023). *Telegram Bot API Documentation*. Retrieved from https://core.telegram.org/bots/api

7. Google. (2024). *Google AI Gemini API Documentation*. Retrieved from https://ai.google.dev/

8. Guido van Rossum & Python Software Foundation. (2023). *Python 3.10 Documentation*. Retrieved from https://docs.python.org/3/

9. Mozilla Developer Network. (2023). *Web Technologies Documentation*. Retrieved from https://developer.mozilla.org/

10. SQLite Consortium. (2023). *SQLite Documentation*. Retrieved from https://www.sqlite.org/docs.html

11. Provos, N., & Mazières, D. (1999). *A Future-Adaptable Password Scheme*. Proceedings of the USENIX Annual Technical Conference.

12. Fielding, R. T. (2000). *Architectural Styles and the Design of Network-based Software Architectures* (Doctoral dissertation). University of California, Irvine.

13. Fette, I., & Melnikov, A. (2011). *The WebSocket Protocol* (RFC 6455). Internet Engineering Task Force.

14. Brown, E. (2018). *Flask Web Development: Developing Web Applications with Python* (2nd ed.). O'Reilly Media.

15. Summerfield, M. (2015). *Rapid GUI Programming with Python and Qt*. Prentice Hall.

---

<div style="page-break-after: always;"></div>

# APPENDICES

## Appendix A: Technical Appendices

*[Note: Complete content from thesis_part4.txt Appendix sections should be inserted here, including:]*

- **Complete List of All Python Functions** (105+ functions)
- **Complete List of All Classes** (10+ classes)
- **File Structure of the Project** (complete directory tree)
- **Code Statistics** (36 files, 6,981 lines of code)
- **All Libraries from requirements.txt** (13 packages with detailed descriptions)
- **Abbreviations List** (80+ technical abbreviations)
- **Figures & Tables List** (35 figures, 33 tables)

## Appendix B: Database Schema SQL

```sql
-- Complete database creation script
-- (Include full schema.py content here)
```

## Appendix C: API Documentation

*[Complete list of all 23 API endpoints with parameters, responses, and examples]*

## Appendix D: Source Code Samples

*[Selected code samples demonstrating key implementations]*

---

**END OF THESIS**

---

## Acknowledgments

I would like to express my sincere gratitude to my supervisor, Mss. Elaf, for her invaluable guidance and support throughout this project. Special thanks to my team members Mohammed Jawhr, Bareen Hawar, Rezdar Qadr, Mohammed Ibrahim, and Zhyar Abdulbasit for their collaboration and dedication.

I am also grateful to Cihan Institute and the IT Department faculty for providing the resources and knowledge necessary to complete this work.

Finally, I thank my family for their continuous encouragement and support throughout my academic journey.

**Srud Syamand**
**April 2025**
