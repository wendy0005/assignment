# BCL1333 Final Assessment video walkthrough

Target length is 6 minutes 20 seconds. Record your screen and explain the program in your own voice. In IntelliJ IDEA, open `MultithreadedAssessment` and keep the original `report_sources/starter` project available in a second window. Use the PDF performance table for the measured figures.

| Time | Show on screen | Explain in your own words |
| --- | --- | --- |
| 0:00–0:40 | Open `Main.java` in the completed project. | Describe the system, what one increment represents and why two workers should produce twice the operation count. |
| 0:40–1:35 | Show `Main.runTest()`, the two constructors, both `start()` calls and both `join()` calls. | Both workers share one counter. Starting both before joining lets their execution overlap. Joining both makes the final read happen after their work. |
| 1:35–2:20 | Show the input checks and interruption handler. Demonstrate zero or text input using the program arguments if time allows. | Explain the default, the distinction between invalid format and nonpositive values, and how interruption cancels a trial instead of reporting a partial total. |
| 2:20–3:45 | In the starter project, set a breakpoint on the original `for (int i = 1; ...)` line. Debug **Debug original loop**. Inspect `repetitions = 1`, then resume past all worker breakpoints. Switch to the completed project and run **Debug one operation**. | Explain why `1 < 1` fails before the first increment. Compare the original count of 0 with the corrected count of 2. The corrected loop starts at 0 and uses the same exclusive upper bound. |
| 3:45–4:50 | Show both increment methods, then run **Compare versions**. | Walk through two threads reading 20 and both storing 21. Show how the synchronized instance method uses the shared counter’s monitor so the two increments occur one at a time. |
| 4:50–6:05 | Show the live output and the five trial table in the PDF. | Explain where the timer starts and stops. The mean was 11.820484 ms without synchronization and 30.842633 ms with it. All five synchronized runs reached 400,000. The naive count was short every time in the recorded experiment. Your live run may produce different timings and counts. |
| 6:05–6:20 | Return to the completed code. | Summarise what the boundary check and the larger trials each demonstrated. |

On macOS, use **Shift-Command-5** and select your microphone under **Options**. Check that the final recording is 5–8 minutes, that the code is legible and that the narration is audible. Add the video link to the SPARK submission with your code and PDF.

## Terminal fallback

From the assessment folder, use a temporary build directory for the completed program.

```sh
assessment_classes=$(mktemp -d)
javac -g -d "$assessment_classes" MultithreadedAssessment/src/Main.java
java -cp "$assessment_classes" Main 1
java -cp "$assessment_classes" Main 200000
java -cp "$assessment_classes" Main 0
```
