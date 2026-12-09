# by marcus eagle
# this section of the code was written with extensive assistance from GPT-6.2 Sol
# comments have been left to demonstrate my understanding

import json # reads and writes the submission list
import re # checks the format of the time fields

import gradio as gr

from organizer import mergeSort # use the sorting function from organizer.py so the interface and the sort are separate

bluePalette = { # set the colors used by the app
    "body_background_fill": "#0b1220",
    "body_text_color": "#e5edf8",
    "body_text_color_subdued": "#aebed4",
    "background_fill_primary": "#152238",
    "background_fill_secondary": "#1b2c46",
    "border_color_primary": "#30435e",
    "block_background_fill": "#152238",
    "block_border_color": "#30435e",
    "block_label_text_color": "#c7d8ee",
    "block_title_text_color": "#e5edf8",
    "input_background_fill": "#0f1b2e",
    "input_background_fill_focus": "#13223a",
    "input_background_fill_hover": "#13223a",
    "input_border_color": "#3b506c",
    "input_border_color_focus": "#78baff",
    "input_placeholder_color": "#91a5bf",
    "button_primary_background_fill": "#2762b8",
    "button_primary_background_fill_hover": "#2e69bf",
    "button_primary_text_color": "#ffffff",
    "button_secondary_background_fill": "#203654",
    "button_secondary_background_fill_hover": "#2c486d",
    "button_secondary_text_color": "#e5edf8",
}
blueTheme = gr.themes.Base().set( # apply the same palette in light and dark mode so the controls match the page
    **bluePalette,
    **{f"{name}_dark": color for name, color in bluePalette.items()},
)

navyBackground = """
body,
.gradio-container {
    background-color: #0b1220;
}

.gradio-container {
    min-height: 100vh;
}

#clear-data { /* give the clear button its own color and add an inner outline to sort */
    background: #492a38;
    border-color: #65404f;
    color: #f2e5eb;
}

#clear-data:hover:not(:disabled) {
    background: #583345;
}

#sort-queue {
    box-shadow: inset 0 0 0 2px #3067ad;
}

#student-id .input-container { /* draw the s in the input with css so it stays there when the user types */
    position: relative;
}

#student-id input[type="text"],
#student-id textarea {
    padding-left: 1.65rem;
}

#student-id .input-container::after {
    content: "S";
    position: absolute;
    top: 50%;
    left: 0.75rem;
    transform: translateY(-50%);
    z-index: 1;
    pointer-events: none;
    color: var(--input-text-color, var(--body-text-color));
    font-weight: 600;
}

.submission-bars { /* line up the bottoms of the bars and allow horizontal scrolling */
    display: flex;
    align-items: flex-end;
    justify-content: safe center;
    gap: 18px;
    height: clamp(200px, calc(100dvh - 450px), 280px);
    overflow-x: auto;
}

.submission-bar {
    display: grid;
    align-content: center;
    gap: 4px;
    flex: 1 0 0;
    min-width: 132px;
    padding: 0 10px;
    background: #254b77;
    border-radius: 8px;
    color: #f2f7ff;
    font-weight: 700;
    text-align: center;
    overflow-wrap: anywhere;
}

.submission-bar .submission-student {
    color: #f2f7ff !important;
}

.submission-bar .submission-time,
.submission-bar .submission-file {
    color: #d7e9ff !important;
}

.submission-student {
    font-size: clamp(1.125rem, 1.8vw, 1.5rem);
    line-height: 1.15;
}

.submission-time {
    font-size: 0.875rem;
    line-height: 1.2;
}

.submission-file { /* cut off long file names so they stay inside a bar */
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
    font-size: 0.8125rem;
    line-height: 1.2;
}

.submission-bar.is-active { /* highlight the bars selected in the current sorting step */
    background: #2d5e97;
    box-shadow: inset 0 0 0 3px #8bd0ff;
}

.sort-controls { /* lay out the playback buttons, slider, and step number */
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 8px;
    margin: 12px 0;
    color: #e5edf8;
}

.sort-controls[hidden],
.submission-bars[hidden] {
    display: none;
}

.sort-controls button {
    padding: 6px 12px;
    border-radius: 6px;
    background: #203654;
    color: #e5edf8;
}

.sort-controls button:hover:not(:disabled) {
    background: #2c486d;
}

.sort-controls button:disabled {
    opacity: 0.5;
}

.sort-controls input {
    flex: 1;
    min-width: 100px;
    accent-color: #78baff;
}

""" # css for the page, the student id prefix, and the bars and playback controls

defaultSubmissions = """[
  {"studentID": "S1042", "submittedAt": 615, "fileName": "essay_s1042.docx"},
  {"studentID": "S2087", "submittedAt": 548, "fileName": "essay_s2087.docx"},
  {"studentID": "S3195", "submittedAt": 590, "fileName": "essay_s3195.docx"},
  {"studentID": "S4126", "submittedAt": 750, "fileName": "essay_s4126.docx"},
  {"studentID": "S5273", "submittedAt": 570, "fileName": "essay_s5273.docx"},
  {"studentID": "S6038", "submittedAt": 605, "fileName": "essay_s6038.docx"}
]""" # start the textbox with sample submissions



def parseSubmissions(submissionData):
    try: # read the whole textbox before adding or sorting so manual edits are included
        submissions = json.loads(submissionData) # turn the text in the box into python data
    except json.JSONDecodeError as error:
        raise gr.Error(f"Check the JSON on line {error.lineno}.") from error

    if not isinstance(submissions, list): # json can also contain a single object or a number, so check for a list
        raise gr.Error("Put the submissions inside square brackets.")

    for number, submission in enumerate(submissions, start=1): # start at 1 so the error messages use the position the user sees
        if not isinstance(submission, dict):
            raise gr.Error(f"Submission {number} must be inside curly braces.")

        studentID = submission.get("studentID")
        submittedAt = submission.get("submittedAt")
        if type(studentID) is int: # turn a number used as an id into a string
            studentID = str(studentID)
        if not isinstance(studentID, str) or not studentID.strip():
            raise gr.Error(f'Enter a studentID in quotes in submission {number}, such as "S1234".')
        if type(submittedAt) is not int or not 0 <= submittedAt < 1440: # check that the time is within one day
            raise gr.Error(f"Enter submittedAt as a whole number from 0 to 1439 in submission {number}.")

        fileName = submission.get("fileName")
        if not isinstance(fileName, str) or not fileName.strip(): # require a file name with text in it
            raise gr.Error(f'Enter a fileName for submission {number}, such as "essay.docx".')

        submission["studentID"] = studentID # keep the normalized id when the list is written back to the textbox

    return submissions


def makeBars(submissions):
    if not submissions: # an empty queue has no earliest or latest time to measure
        return []

    earliest = min(submission["submittedAt"] for submission in submissions) # use the range of times in this queue for the bar heights
    latest = max(submission["submittedAt"] for submission in submissions)
    bars = []
    for submission in submissions:
        submittedAt = submission["submittedAt"]
        height = 75 if earliest == latest else 42 + 58 * (submittedAt - earliest) / (latest - earliest) # use the same height if all the times are tied, scale heights from 42 to 100 percent so the shortest bar still has room for its labels
        hours, minutes = divmod(submittedAt, 60) # split the time into hours and leftover minutes
        period = "a.m." if hours < 12 else "p.m."
        displayHour = hours % 12 or 12 # turn 0 and 12 into 12 on the clock, and turn 13 through 23 into 1 through 11
        bars.append({ # send the height and labels the chart needs for this bar
            "height": height,
            "studentID": submission["studentID"],
            "time": f"{displayHour}:{minutes:02d} {period}",
            "fileName": submission.get("fileName"),
        })

    return bars


def clearData(submissionData, pendingClear):
    if pendingClear is None or pendingClear != submissionData: # ask again if the data has changed
        return gr.skip(), gr.skip(), "Click again to confirm", submissionData # keep the data and bars on the first click

    return "[]", {"bars": [], "steps": []}, "Clear data", None # clear the data and chart on the second click, then reset the button and confirmation


def sortQueue(submissionData):
    submissions = parseSubmissions(submissionData)
    graph = buildSortGraph(submissions) # record the animation while merge sort is running
    finalOrder = graph["steps"][-1]["order"] # get the order from the last sorting step
    sortedSubmissions = [submissions[index] for index in finalOrder] # look up each record by its index in the final order
    return graph, json.dumps(sortedSubmissions, indent=2) # send the steps to the chart and put the sorted json back into the textbox


def addSubmission(submissionData, studentID, hourText, minuteText, period, fileName):
    studentID = (studentID or "").strip() # treat empty fields as blank and remove extra spaces around what the user typed
    if studentID[:1].upper() == "S": # remove a typed s before adding the prefix
        studentID = studentID[1:].strip()
    fileName = (fileName or "").strip()
    if not studentID or not fileName:
        raise gr.Error("Enter both a student ID and a file name.")

    hourText = (hourText or "").strip() # check the hour, minute, and am or pm before converting the time
    minuteText = (minuteText or "").strip()
    if not re.fullmatch(r"0?[1-9]|1[0-2]", hourText):
        raise gr.Error("Enter an hour from 1 to 12.")
    if not re.fullmatch(r"[0-5]?[0-9]", minuteText):
        raise gr.Error("Enter minutes from 0 to 59.")
    if period not in ("a.m.", "p.m."):
        raise gr.Error("Select a.m. or p.m.")

    hour, minute = int(hourText), int(minuteText) # convert the hour and minute from text so they can be used in the calculation
    submittedAt = (hour % 12 + (12 if period == "p.m." else 0)) * 60 + minute # use 0 for 12 a.m. and add 12 hours for p.m.
    submissions = parseSubmissions(submissionData)
    submissions.append({ # put the new submission at the end so the next sort starts with it there
        "studentID": "S" + studentID,
        "submittedAt": submittedAt,
        "fileName": fileName,
    })
    graph = {"bars": makeBars(submissions), "steps": []} # draw the bars in list order without playing a sort
    return json.dumps(submissions, indent=2), graph, "", "", "", None, "" # update the list and chart, then clear the text fields and the am or pm selection


def buildSortGraph(submissions):
    positions = {id(submission): index for index, submission in enumerate(submissions)} # give each bar its own index even if the ids and times match
    order = list(range(len(submissions))) # start with the bars in the order they were entered
    steps = [{"order": order[:], "active": []}]

    def recordStep(start, group, _message, active): # merge sort calls this during the sort with the group it is working on and which bars to highlight
        order[start:start + len(group)] = [positions[id(submission)] for submission in group] # update the part of the list being merged
        steps.append({
            "order": order[:], # save a copy so the next step does not change this one
            "active": [positions[id(submission)] for submission in active],
        })

    sortedSubmissions = mergeSort(submissions, recordStep) # pass in the callback so every step is saved as the queue is sorted
    recordStep(0, sortedSubmissions, "", ()) # save the final order with no bars highlighted
    return {"bars": makeBars(submissions), "steps": steps}



chartTemplate = """
<div class="sort-controls" hidden>
    <button type="button" data-action="back">Back</button>
    <button type="button" data-action="play">Play</button>
    <button type="button" data-action="next">Next</button>
    <input type="range" min="0" value="0" step="1" aria-label="Sort step">
    <span class="sort-count"></span>
</div>
<div class="submission-bars" aria-label="Submission bars" hidden></div>
""" # html for the controls and an empty area that javascript fills with bars

chartScript = """
let timer = null; // store the playback timer, current step, bar elements, and saved frames
let step = 0;
let bars = [];
let frames = [];
const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)"); // check if the user has asked their browser for less motion

function updateControls() { // keep the buttons and slider in sync with the step being shown
    const last = frames.length - 1;
    const controls = element.querySelector(".sort-controls");
    controls.querySelector('[data-action="back"]').disabled = step === 0; // disable the back button at the start and the next button at the end
    controls.querySelector('[data-action="next"]').disabled = step === last;
    controls.querySelector('[data-action="play"]').textContent =
        timer !== null ? "Pause" : step === last ? "Replay" : "Play";

    const slider = controls.querySelector("input");
    slider.max = last; // make the slider run from step zero to the last recorded step
    slider.value = step;
    updateStepCount(slider);
}

function updateStepCount(slider) {
    const label = "Step " + slider.value + " of " + slider.max;
    slider.setAttribute("aria-valuetext", label); // give screen readers the same step count shown next to the slider
    element.querySelector(".sort-count").textContent = label;
}

function stopPlayback() {
    clearInterval(timer); // stop automatic playback before switching to manual controls or loading new data
    timer = null;
}

function drawFrame(nextStep, animate = true) {
    step = nextStep;
    const chart = element.querySelector(".submission-bars");
    const frame = frames[step];
    const oldPositions = bars.map(bar => bar.getBoundingClientRect().left); // save where each bar is before moving it
    const highlighted = new Set(frame.active); // look up which bars need a highlight and cancel any slides still running
    for (const bar of bars) {
        for (const animation of bar.getAnimations()) animation.cancel();
    }
    const scrollLeft = chart.scrollLeft; // save the horizontal scroll position before rearranging the bars
    for (const index of frame.order) {
        const bar = bars[index];
        bar.classList.toggle("is-active", highlighted.has(index));
        chart.append(bar); // appending an existing bar moves it to the end, so repeating this makes the new order
    }
    chart.scrollLeft = scrollLeft;
    if (animate && !reducedMotion.matches) { // skip the slide on the first draw or when reduced motion is on
        const distances = bars.map((bar, index) => oldPositions[index] - bar.getBoundingClientRect().left); // find how far each bar moved so it can slide into place
        bars.forEach((bar, index) => {
            if (Math.abs(distances[index]) < 1) return; // skip bars that stayed in the same spot
            bar.animate( // start each bar at its old spot and slide it to where it now belongs
                [{transform: "translateX(" + distances[index] + "px)"}, {transform: "translateX(0)"}],
                {duration: 300, easing: "ease-in-out"},
            );
        });
    }
    updateControls();
}

function play() {
    if (step === frames.length - 1) drawFrame(0, false); // start over if the sort is finished
    timer = setInterval(() => { // move forward every 520 milliseconds and stop after showing the last step
        const next = step + 1;
        if (next === frames.length - 1) stopPlayback();
        drawFrame(next);
    }, 520);
    updateControls();
}

function loadChart() {
    stopPlayback();
    step = 0;
    const data = props.value; // get the new bars and steps that were sent from python
    const chart = element.querySelector(".submission-bars");
    const controls = element.querySelector(".sort-controls");
    frames = data?.steps ?? [];
    bars = (data?.bars ?? []).map(({height, studentID, time, fileName}) => { // make one page element for each record and give it the height calculated in python
        const bar = document.createElement("div");
        bar.className = "submission-bar";
        bar.style.height = height + "%";
        const student = document.createElement("span");
        student.className = "submission-student";
        student.textContent = "Student: " + studentID;
        const submitted = document.createElement("span");
        submitted.className = "submission-time";
        submitted.textContent = "Submitted at: " + time;
        const file = document.createElement("span");
        file.className = "submission-file";
        file.textContent = "File name: " + (fileName || "-");
        file.title = file.textContent; // show the full file name on hover if it gets cut off inside the bar
        bar.append(student, submitted, file);
        return bar;
    });
    chart.replaceChildren(...bars); // replace the old bars and only show the playback controls if there are recorded steps
    chart.hidden = bars.length === 0;
    controls.hidden = frames.length === 0;
    if (frames.length) {
        drawFrame(0, false);
        if (frames.length > 1) play(); // play automatically when there are steps to show
    }
}

element.addEventListener("click", event => {
    const action = event.target.dataset.action; // read which chart button was clicked
    if (!action || !frames.length) return;
    if (action === "play" && timer === null) {
        play();
        return;
    }
    stopPlayback();
    if (action === "back") drawFrame(Math.max(0, step - 1)); // keep the step inside the range when moving backwards or forwards
    else if (action === "next") drawFrame(Math.min(frames.length - 1, step + 1));
    else updateControls();
});

element.addEventListener("pointerdown", event => { // pause before dragging so playback does not move the slider out from under the user
    if (!event.target.matches('input[type="range"]') || timer === null) return;
    stopPlayback();
    updateControls();
});

element.addEventListener("input", event => { // preview the step number while the slider moves
    if (!event.target.matches('input[type="range"]') || !frames.length) return;
    stopPlayback();
    updateStepCount(event.target); // show the step number while the slider is being dragged
});

element.addEventListener("change", event => { // draw the chosen step once the slider change is committed
    if (!event.target.matches('input[type="range"]') || !frames.length) return;
    stopPlayback();
    drawFrame(Number(event.target.value)); // move the bars when the user has picked a step
});

watch("value", loadChart); // redraw when python sends new chart data
loadChart();
""" # javascript for building the chart and playing the saved steps

with gr.Blocks(title="TA Grading Queue Organizer") as app: # build the app interface
    with gr.Row(): # put the entry fields in one row and group the three time inputs together
        studentID = gr.Textbox(
            label="Student ID", placeholder="7012", elem_id="student-id", interactive=True
        )
        with gr.Row():
            hour = gr.Textbox(label="Hour", placeholder="1", min_width=64, interactive=True)
            minute = gr.Textbox(label="Minute", placeholder="30", min_width=68, interactive=True)
            period = gr.Dropdown(
                choices=["a.m.", "p.m."],
                value=None,
                label="AM/PM",
                min_width=88,
                filterable=False,
                interactive=True,
            )
        fileName = gr.Textbox(label="File name", placeholder="essay.docx", interactive=True)
    addButton = gr.Button("Add submission", variant="primary", elem_id="add-submission")

    submissionData = gr.Textbox( # show sample data at first and let the user edit or paste a full list
        label="Submission data",
        value=defaultSubmissions,
        interactive=True,
        lines=6,
        max_lines=6,
        placeholder='[{"studentID": "S1234", "submittedAt": 600, "fileName": "assignment.docx"}]',
    )

    clearButton = gr.Button("Clear data", elem_id="clear-data")
    sortButton = gr.Button("Sort queue", elem_id="sort-queue")

    pendingClear = gr.State() # remember the exact textbox contents between the first and second clear clicks
    submissionGraph = gr.HTML(html_template=chartTemplate, js_on_load=chartScript) # give the chart its html and run the script when gradio loads it
    clearButton.click( # send the textbox and confirmation to clearData, then update the list, chart, button, and state
        clearData,
        inputs=[submissionData, pendingClear],
        outputs=[submissionData, submissionGraph, clearButton, pendingClear],
        show_progress="hidden",
        concurrency_id="queue",
    )
    addEvent = addButton.click( # send the form fields to addSubmission and use its return values to update and reset the form
        addSubmission,
        inputs=[submissionData, studentID, hour, minute, period, fileName],
        outputs=[submissionData, submissionGraph, studentID, hour, minute, period, fileName],
        show_progress="hidden",
        concurrency_id="queue",
    )
    addEvent.success( # flash green once the submission has been added
        fn=None,
        show_progress="hidden",
        js="""() => {
            const button = document.querySelector("button#add-submission, #add-submission button");
            if (button) {
                button.animate(
                    [{background: "#15803d", color: "#ffffff"}, {}],
                    {duration: 650, easing: "ease-out"}
                );
            }
            return [];
        }""",
    )
    sortButton.click( # send the current list to sortQueue and use the result for both the chart and textbox
        sortQueue,
        inputs=submissionData,
        outputs=[submissionGraph, submissionData],
        show_progress="hidden",
        concurrency_id="queue",
    )

if __name__ == "__main__": # start the web app when this file is run directly
    app.launch(theme=blueTheme, css=navyBackground, footer_links=[])
