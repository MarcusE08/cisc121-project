# Merge Sort - TA Grading Queue Organizer

## Demos

Two demo videos have been supplied in the Demos folder: A demo showcasing the sort queue and add submission functions, and a demo showcasing the clear data function.


## Problem Breakdown & Computational Thinking

I've chosen to complete the TA Grading Queue Organizer. I have also chosen Merge Sort to complete this task, as, when two submissions have the same timestamp, the merge step will keep the items in the same order as the original list. This ensures a stable sort.

The only preconditions are that each submission has a valid submittedAt value that the app can look at. Order does not matter, and it can be empty or contain one submission. Missing or invalid timestamps will produce an error that notifies the user.

As for the simulation, I plan on displaying each submission as a rectangle in a chart, and they will be reordered visually. I will include "Next", "Back", and "Pause" buttons for the user.


### Decomposition:

The steps this app will follow are:

1. Store submissions in a list. Each will contain a student ID, submission time, and file name.
2. Allow the user to add a submission, and check that the information is valid. This will append the data and update the bars.
3. Use merge sort to organize the submissions by submission time:
      I. Split the list into smaller groups until each group contains one submission.
      II. Merge pairs of groups by repeatedly comparing their smallest (earliest) submission.
      III. Put the earlier submission into the merged group.
4. Save the sorting steps so the user can view the process.
5. Display the finished queue, now in order.


### Pattern Recognition:

Merge sort works by repeatedly splitting a group in half, then merging groups by comparing their earliest submissions. Each small group is already sorted, so merging two smaller sorted groups produces a larger sorted group. This process repeats until all submissions are in order in a single queue.

If two submissions have the same timestamp, the merge step will take the submission from the left group first. This keeps the original order.


### Abstraction:

Each submission will be shown as a rectangle on a chart containing its student ID, submission time, and file name. During the simulation, the app will highlight the two submissions being compared and show which one moves into the merged group. The user will be able to use "Next", "Back", and "Pause" buttons to follow along. There will also be a "Clear data" button that clears the data and bars. It will take two clicks to erase.

Anything not necessary to understanding the sort will not be displayed to the user, such as variables or recursive calls.


### Algorithm Design:

The input will be a list of submissions. Each submission will contain a studentID (string), submittedAt (integer, minutes past midnight), and fileName (string). The inputted time from the user will be converted into minutes after midnight for easier sorting. This will be done through the "Add submission" button, which will append the data and update the bars. The app will check that each submission has all of the required information and a valid submission time. If the information is invalid, it will notify the user through an error. If it's valid, it will add the submission to the data set. Once all submissions have been added, the user can use the "Sort queue" button to start the sort. This button also replaces the submission data with the sorted data.


## Flow Chart (Generated with GPT-6 Luna):

```text
+---------------------------------+
| Start with sample submissions   |
+---------------------------------+
                      |
                      v
+---------------------------------+
| What does the user click?       |
+---------------------------------+
         |
         +--> Add submission
         |        |
         |        v
         |    Is the input valid?
         |        |
         |        +-- No --> Show an error
         |        |
         |        +-- Yes -> Add the submission to the end
         |                        |
         |                        v
         |                   Update the bars
         |
         +--> Sort queue
         |        |
         |        v
         |    Is the submission data valid?
         |        |
         |        +-- No --> Show an error
         |        |
         |        +-- Yes -> Split, compare, and merge
         |                        |
         |                        v
         |                   Replace the data with the sorted list
         |                   and play the recorded sorting steps
         |                        |
         |                        v
         |                   Use Play/Pause, Back, Next, or the slider
         |
         +--> Clear data
                  |
                  v
              Show "Click again to confirm"
                  |
                  v
              On the second click, clear the list and the bars
```


After any action, the user can choose another action.


## Steps To Run

1. Open a terminal in the project folder containing app.py and organizer.py
2. Install Gradio with "python -m pip install gradio==6.33.0"
3. Run the app with "python app.py"
4. Open the local URL printed in the terminal
5. To stop the app, press Ctrl+C in the terminal


## Testing

I used GPT-6.2 Astra to run automated tests on the app's Python functions.

Default submissions -- Expected the six submissions to sort from earliest to latest. The actual order was S2087, S5273, S3195, S6038, S1042, S4126.

Matching times -- Expected submissions with the same time to keep their original order. The sorted queue kept them in that order.

Empty queue and one submission -- Expected the empty queue to stay empty and the single submission to stay in place. Both cases returned the expected result.

Midnight, noon, and 11:59 p.m. -- Expected the app to store these times as 0, 720, and 1439 minutes after midnight. It stored all three correctly.

Invalid time -- Expected the app to reject "1440" for "submittedAt". It showed an error asking for a whole number from 0 to 1439.

Invalid JSON -- Expected the app to identify the line to check. The error message identified line 1 for the test input.

Invalid file name -- Expected Add submission and Sort queue to reject missing, blank, or non-text file names in the JSON. Both actions rejected those inputs and accepted valid file names.


## Render Link

https://cisc121-project-xkjc.onrender.com/


## Author

Marcus Eagle


## AI Acknowledgement

ChatGPT (GPT-6 Luna, GPT-6.2 Sol, and GPT-6.2 Astra) was used in the creation of this program for the README flowchart, program testing, and extensive assistance in writing the GUI code.