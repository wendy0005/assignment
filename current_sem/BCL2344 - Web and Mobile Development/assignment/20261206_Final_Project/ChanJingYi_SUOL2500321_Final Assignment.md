# Where Did My Money Go?

## An Android Spending Diary with Weekly Summaries and Budget Insights

**Final Assessment: Project (40%)**

**Course:** BCL2344 - Web and Mobile Development  
**Programme:** Bachelor of Computer Science (Honours) ODL  
**Faculty:** Faculty of Engineering, Built Environment, and Information Technology  
**University:** SEGi University

**Student Name:** Chan Jing Yi  
**Student ID:** SUOL2500321  
**Semester:** September, AY 2026  
**Date:** 6 December 2026

<!-- page -->

# 1. Introduction and Project Overview

## 1.1 Introduction of the Developed Application

Where Did My Money Go? is an Android mobile application developed with Flutter and SQLite to help individuals understand everyday personal spending through a structured diary, weekly category summaries, personal budget alerts, and rule based spending insights. Many people reach the end of a week aware that their balance has fallen, yet they struggle to reconstruct which small, frequent purchases accounted for the total. Rather than imposing double entry accounting or requesting sensitive banking credentials, the application converts manually logged Malaysian ringgit (MYR) transactions into an interpretable weekly picture.

Each recorded expense captures a positive monetary amount in MYR, a spending category chosen from five everyday groups (Food and Drinks, Transport, Shopping, Bills, and Other), a local calendar date, and an optional descriptive note such as "Lunch at campus". Entries are persisted locally on the device and immediately reflected across three top level destinations: Diary, Summary, and Budget. All figures remain traceable to the underlying diary records, ensuring that every total, percentage share, and budget warning can be inspected down to the individual purchase.

## 1.2 Aims and Objectives

The first objective was to provide frictionless expense entry and correction from the main diary screen. Users can log a valid purchase in seconds, inspect entries grouped by local calendar date with daily subtotals, filter records by category or Monday to Sunday week, and edit or delete existing entries with confirmation safeguards.

The second objective was to transform raw diary entries into transparent weekly summaries. For any selected Monday to Sunday week, the application calculates total recorded spending, category totals, and percentage shares, paired with a horizontal bar visualisation and explicit text values. A comparison panel reports the absolute and percentage difference against the preceding calendar week when a baseline exists.

The third objective was to make a personal weekly spending limit visible without misleading assumptions. Users define a single positive weekly budget limit that triggers an in app warning at 80% utilisation and an alert when spending reaches or exceeds 100% of the limit. When no limit is configured, the interface prompts the user to set one rather than displaying fabricated warnings.

The fourth objective was to deliver encouraging, rule based insights and reliable offline persistence. Deterministic rules highlight the largest category share, the most frequently recorded category, and week to week shifts while preserving all data across application restarts in local SQLite storage.

## 1.3 Target Users

The primary target audience consists of university students and young adults managing weekly allowances or entry level incomes across cash, debit cards, and electronic wallets. Because everyday spending is fragmented across multiple payment channels, reviewing a single bank statement rarely captures the full picture. These users benefit from a lightweight, single device diary that requires no account registration, works offline, and uses neutral, non judgmental language to encourage regular reflection.

# 2. Technologies, Tools, and System Architecture

## 2.1 Technologies and Tools Used

The application targets Android devices and is implemented in Dart using the Flutter framework (Flutter, n.d.-b). Flutter enables a single declarative widget hierarchy styled with Material Design 3 components, adaptive spacing, and accessible semantic labels (Google, n.d.). Local structured persistence is handled by SQLite through the `sqflite` plugin, which stores expense records and user budget settings in an on device relational database (Flutter, n.d.-a; Tekartik, n.d.).

To eliminate floating point rounding errors in currency arithmetic, all monetary amounts are converted to whole number sen (integers) at input validation and formatted back to `RM` strings only for display. Date and week formatting leverages the `intl` package, while unit and widget verification uses `flutter_test` paired with `sqflite_common_ffi` for deterministic in memory SQLite testing.

## 2.2 Modular Architecture and Data Schema

The codebase follows a clean separation between data models, persistence, pure domain calculation, reactive state management, and presentation screens. Figure 1 illustrates the data flow from user interaction down to SQLite storage and back to the three primary navigation tabs.

```mermaid
flowchart LR
    UI["Presentation Screens (Diary, Summary, Budget, Form)"] --> Store["SpendingStore (ChangeNotifier)"]
    Store --> Calc["SpendingCalculator (Pure Domain Logic)"]
    Store --> DB["DatabaseHelper (sqflite)"]
    DB --> SQLite[("SQLite Database (expenses, settings)")]
```

*Figure 1. Layered application architecture connecting Material 3 screens, reactive state management, pure weekly calculation logic, and local SQLite persistence.*

Within SQLite, the `expenses` table stores `id` (integer primary key), `amount_sen` (non null integer), `category` (text storage key), `date` (ISO local date `YYYY-MM-DD` with an index for fast range queries), `note` (nullable text), and `created_at` (ISO timestamp). A separate `settings` key value table stores `weekly_budget_sen` so the user's spending limit persists independently of diary entries.

# 3. Implemented Features

## 3.1 Quick Expense Entry, Validation, and Spending Diary

The Diary tab serves as the primary landing screen, displaying a Monday to Sunday week selector, a summary banner of total recorded spending for the active week, horizontal category filter chips, and expenses grouped chronologically by local date with daily totals. When the active week's recorded spending reaches at least 80% of the configured weekly limit, an interactive budget alert strip appears inside the header card and links directly to the Budget tab.

Tapping the Add Expense button opens a dedicated entry form accepting an amount in MYR, a category selection, a local date, and an optional note capped at 80 characters. Input validation rejects empty values, zero or negative amounts, values exceeding two decimal places, missing categories, and future calendar dates. Upon saving, the form returns to the Diary with a floating confirmation message and immediately updates all totals. Tapping any diary row opens the same form in edit mode, where the user can modify fields or delete the record after confirming a warning dialogue.

<div class="screenshot-grid">
  <div class="shot">
    <img src="report_assets/01_diary_populated.png" alt="Spending Diary screen">
    <p class="caption"><em>Figure 2. Spending Diary displaying grouped daily totals, category filters, and an active 80% budget alert.</em></p>
  </div>
  <div class="shot">
    <img src="report_assets/02_add_expense.png" alt="Add Expense form">
    <p class="caption"><em>Figure 3. Add Expense form with MYR input, category chips, date picker, and optional note.</em></p>
  </div>
  <div class="shot">
    <img src="report_assets/03_edit_expense.png" alt="Edit Expense screen">
    <p class="caption"><em>Figure 4. Edit Expense mode supporting record updates and confirmed deletion.</em></p>
  </div>
</div>

## 3.2 Weekly Summary, Comparison, and Friendly Insights

The Summary tab translates raw diary entries into a structured Monday to Sunday overview. At the top, a summary card presents the total recorded spending and entry count for the selected week. Below it, the Category Breakdown card renders a colour coded horizontal bar chart alongside explicit `RM` totals and rounded percentage shares for each category, ensuring information is never conveyed through bar length or colour alone. Tapping any populated category row navigates directly to the Diary pre filtered to that category and week.

```mermaid
flowchart TD
    Week["Select Mon to Sun Week"] --> Check{"Any entries in week?"}
    Check -- "No" --> Empty["Display explicit no records state"]
    Check -- "Yes" --> Totals["Compute category totals and shares"]
    Totals --> Prev{"Preceding week total > 0?"}
    Prev -- "No" --> NoBase["Show no recorded baseline notice"]
    Prev -- "Yes" --> Diff["Compute RM difference and percentage change"]
```

*Figure 5. Decision flow for weekly summary aggregation and week to week baseline comparison.*

Beneath the breakdown, the Week to Week Comparison panel compares the active week against the preceding Monday to Sunday period. Percentage change is calculated only when the preceding week contains entries totalling more than RM0.00; otherwise, the panel states that no recorded baseline exists. An explicit explanatory note reminds users that logging fewer purchases lowers the recorded total and does not necessarily indicate reduced actual spending.

<div class="screenshot-grid two-col">
  <div class="shot">
    <img src="report_assets/04_summary_breakdown.png" alt="Weekly Summary and Category Breakdown">
    <p class="caption"><em>Figure 6. Weekly Summary showing RM160.00 total, 40% Food and Drinks share, and category bars.</em></p>
  </div>
  <div class="shot">
    <img src="report_assets/05_summary_insights.png" alt="Week to Week Comparison and Friendly Insights">
    <p class="caption"><em>Figure 7. Week to week comparison against RM180.00 and rule based spending insight cards.</em></p>
  </div>
</div>

## 3.3 Weekly Budget and In App Warnings

The Budget tab manages a single personal weekly spending limit stored in SQLite. When no limit is set, the screen displays the current week's recorded total and invites the user to configure a limit without generating false alerts. Once a positive limit is saved, the card renders a progress bar, a textual status badge, the remaining or over budget amount in MYR, and clear threshold explanations.

Budget states follow four deterministic tiers evaluated by `SpendingCalculator.evaluateBudget`: normal operation below 80% utilisation, an amber warning at or above 80% utilisation (such as RM160.00 against a RM200.00 limit, displaying "80% used" and "RM40.00 remaining"), a limit reached state at exactly 100%, and an over budget alert displaying the exact excess (such as "RM10.00 over budget"). Every add, edit, or delete operation in the Diary immediately triggers recalculation across both the Budget tab and the Diary header alert.

<div class="screenshot-grid single-col">
  <div class="shot">
    <img src="report_assets/06_budget_warning.png" alt="Weekly Budget screen with 80% warning">
    <p class="caption"><em>Figure 8. Weekly Budget screen showing the RM200.00 limit, 80% warning badge, and RM40.00 remaining.</em></p>
  </div>
</div>

# 4. Verification, Challenges, and Solutions

## 4.1 Automated Verification

All core calculations, validation rules, SQLite CRUD operations, and navigation flows were verified through automated unit and widget tests (`flutter test`) using `sqflite_common_ffi` in memory. Seven test suites validated rejection of zero, negative, three decimal, and future dated inputs; insertion, update, and deletion persistence; Monday and Sunday week boundary inclusion; empty week and zero baseline comparison handling; exact 80%, 100%, and over budget alert thresholds; and end to end rendering across the Diary, Summary, and Budget tabs. All seven test suites passed without errors after the final code edit.

## 4.2 Challenges Faced and Solutions Implemented

The first technical challenge involved floating point precision when summing multiple decimal currency entries. Standard binary floating point arithmetic can introduce small representation errors across repeated additions. Storing every amount as an integer number of sen (`amount_sen`) and formatting `RM` strings solely at the presentation boundary eliminated rounding drift while keeping database aggregation exact.

The second challenge involved testing SQLite persistence inside Flutter's widget test harness. Widget tests execute inside a `FakeAsync` zone, which caused `sqflite_common_ffi` background isolate calls to stall when invoked directly inside `testWidgets`. Wrapping database initialisation, seeding, and teardown inside `tester.runAsync` resolved the deadlock and allowed full integration verification against real SQL queries.

The third challenge concerned week boundary consistency across local timezones. Comparing raw `DateTime` objects with time components can misclassify late Sunday evening entries. Normalising every expense date to local midnight (`DateTime(year, month, day)`) before storage and week range checks guaranteed consistent Monday to Sunday grouping.

# 5. Conclusion

Where Did My Money Go? successfully delivers the Android spending diary, weekly category summary, week to week comparison, personal budget warning system, and rule based insights specified in the project proposal. By combining integer sen arithmetic, local SQLite CRUD persistence, and accessible Material 3 interfaces, the application turns everyday manual expense logging into clear, traceable weekly feedback without external servers or banking permissions. Future iterations could build upon this modular foundation to support optional CSV export or multi week trend charts while retaining the lightweight offline core.

# References

Flutter. (n.d.-a). *Persist data with SQLite*. Retrieved December 2, 2026, from https://docs.flutter.dev/cookbook/persistence/sqlite

Flutter. (n.d.-b). *FAQ*. Retrieved December 2, 2026, from https://docs.flutter.dev/resources/faq

Google. (n.d.). *Material Design 3*. Retrieved December 2, 2026, from https://m3.material.io/

Tekartik. (n.d.). *sqflite: SQLite plugin for Flutter*. pub.dev. Retrieved December 2, 2026, from https://pub.dev/packages/sqflite
