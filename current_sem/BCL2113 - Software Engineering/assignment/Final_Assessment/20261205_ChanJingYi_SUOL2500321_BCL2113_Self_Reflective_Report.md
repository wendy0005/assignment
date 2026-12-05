# Self-Reflective Report

BCL2113 Software Engineering · Final Assessment (40%)

Chan Jing Yi · SUOL2500321

## Part A. Personal Learning Reflection

### Requirements engineering

The Camu LMS assignment made the difference between a user complaint and a requirement concrete for me. A student who cannot find a deadline is describing an experience. Before proposing a fix, I need to establish which view the student used, what that view was meant to show and whether the lecturer had published the item. In my proposal, I expressed the need as a rule: the same published deadline and submission status should appear in each assignment view. I now judge a requirement by whether a user can recognise the intended behaviour and a tester can verify it. In a future student portal project, I would ask students to walk through a real deadline check, confirm the publishing rules with a lecturer and link each accepted requirement to a test.

### Agile development with Scrum

In the LMS proposal, I planned a two week Sprint around a working submission flow. The design included file validation, storage and a receipt. Planning these as a single increment changed how I think about progress. A completed upload screen has limited value if a student still cannot tell whether the file reached the university. The Sprint Review gives stakeholders a chance to inspect that behaviour and adjust priorities based on what they see (Schwaber & Sutherland, 2020). For my next group project, I would give each Sprint a goal that we can demonstrate. I would ask a classmate to try the full workflow and bring any confusion back to the backlog before adding secondary features.

### Boundary value analysis

The case study used an exercise in which passwords from 8 to 16 characters were valid. A test at 12 characters would still pass if the implementation wrongly rejected passwords of exactly 8 or 16 characters. Testing 7, 8, 9, 15, 16 and 17 made the expected behaviour at both limits explicit (ISTQB, 2024). That exercise changed what I count as a convincing test. I now select inputs that would expose a particular mistake and write the expected result before running them. In a future project with a file size limit, I would test exactly at the limit and one byte on either side. I would also test what happens after an interrupted upload, since that failure concerns the state of the submission rather than the size boundary.

## Part B. Challenges and Problem-Solving

My main challenge was deciding how much confidence to place in the evidence for my Camu LMS proposal. The student feedback suggested that assignment information was hard to find, but the sample was small. An item missing from one view could have several explanations. It might be unpublished, or it might be accessible through the course content. A later check found assessment material in the Software Engineering course content. That confirmed one route for that course, while the cause of the reports from other students remained uncertain. The design also had to distinguish two student needs: knowing when the work was due and knowing whether a file had been accepted.

I addressed the first part of the challenge by documenting the limits of the feedback and treating the requirements as provisional. I specified consistent deadline information across assignment views and proposed receipts as a separate improvement. That distinction kept a design idea from being presented as a finding from the feedback. I also defined when a receipt should appear. The proposal required both file storage and creation of the submission record before showing a success receipt. This gave me a concrete expected result for a failure case: if the file transfer stops or the record cannot be saved, the student should see a clear failure status and receive no success receipt.

My strongest decision was turning a broad usability problem into observable behaviours. The main weakness was that I had more evidence about the student view than about lecturer publishing and administrative rules. If I repeated the assignment, I would ask a lecturer and a student to walk through the same assessment from publication to submission. I would record each reported issue alongside the view, the account role, the expected result and the result observed. I would then ask both participants to review the proposed behaviour for an unpublished item, a successful upload and a failed upload. This would let me separate what I had verified from what still needed an explanation. I learned to carry uncertainty into the specification explicitly and to plan a check that can resolve it.

## Part C. Future Outlook and Professional Growth

### AI assistance in software development

AI tools can help suggest test cases, explain unfamiliar code or draft a small implementation. Their output can look plausible while missing a requirement or an exception. For example, generated validation code might accept an oversized file even though it handles ordinary files correctly. GitHub (n.d.) recommends checking generated changes against project context and verifying them through review and tests. When course or workplace rules permit these tools, I would define the expected behaviour first, review the proposed changes and use tests I can explain. I would keep private student data out of prompts.

### Continuous integration and automated checks

Continuous integration combines frequent integration of changes with an automated build and tests (Fowler, 2024). I see its growing use in routine code review as a practical way to catch regressions while a change is still small. For an LMS prototype, an automated check could catch a change that issues a receipt after storage fails. That result would tell the team where to investigate. I would still ask users to review what the failure message tells them and whether they know what to do next.

### Growth plan

Over the next eight weeks, I would build a small submission prototype with synthetic data. In the first month, I would define acceptance criteria and write automated tests for a normal upload, a file at the size limit and a failed upload. In the second month, I would run the tests on each proposed change, practise diagnosing failures from the build logs and ask a peer to review the workflow. My main areas for improvement are writing reproducible tests and explaining design decisions in review. I would assess progress by demonstrating that a test catches a deliberately introduced regression and by recording one improvement made after peer feedback.

## References

Fowler, M. (2024, January 18). *Continuous integration*. <https://martinfowler.com/articles/continuousIntegration.html>

GitHub. (n.d.). *Review AI-generated code*. GitHub Docs. <https://docs.github.com/en/copilot/tutorials/review-ai-generated-code>

International Software Testing Qualifications Board (ISTQB). (2024). *Certified Tester Foundation Level syllabus* (Version 4.0.1, Section 4.2.2). <https://istqb.org/certifications/certified-tester-foundation-level-ctfl-v4-0/>

Schwaber, K., & Sutherland, J. (2020). *The Scrum Guide*. <https://scrumguides.org/scrum-guide.html>
