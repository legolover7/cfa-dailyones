var days = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
var months = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"];

var selected_day = new Date().getDate();
var selected_weekday = days[new Date().getDay()];
var selected_month = new Date().getMonth();
var selected_year = new Date().getFullYear();

var day_data = {}

var leader_data = [
    ["", ""],
    ["", ""],
    ["", ""],
    ["", ""]
]
let times = ["OPEN - 10:30AM", "10:30AM - 2:00PM", "2:00PM - 4:00PM", "4:00PM - CLOSE"];
for (let i = 0; i < 4; i++) {
    leader_data[i][0] = times[i]
}

var safe_data = ["1. ", "2. ", "3. ", "4. "];
var erqa = "";
var directors_oncall = "";
var truck_leader = "";

let sheet = document.getElementById("sheet");
breakfast_positions = ["Breader", "Machines", "Rotation", "Primary 1", "Primary 2", "Secondary 1", "Secondary 2", "Eggs", "Prep", "Dishes", "Stock/clean"]
lunch_positions = ["Breader", "Machines", "Rotation", "Primary 1", "Setups", "Buns", "Secondary 1", "Secondary 2", "Fries", "Prep", "Dishes", "Stock/clean"]

var current_day = "Monday";
var current_user_roles = [];
function reset_info() {
    leader_data = [
        ["", ""],
        ["", ""],
        ["", ""],
        ["", ""]
    ]
    let times = ["OPEN - 10:30AM", "10:30AM - 2:00PM", "2:00PM - 4:00PM", "4:00PM - CLOSE"];
    for (let i = 0; i < 4; i++) {
        leader_data[i][0] = times[i]
    }
    safe_data = ["1. ", "2. ", "3. ", "4. "]
    directors_oncall = ""
    truck_leader = "";

    erqa = ""
}
function clear_day_data() {
    day_data = {
        "Breakfast": {},
        "Lunch": {},
        "Dinner": {}
    }
    // Initialize the breakfast daypart
    for (let i = 0; i < breakfast_positions.length; i++) {
        let empty_row = [];
        for (let j = 0; j < 5; j++) {
            empty_row.push("");
        }
        day_data["Breakfast"][breakfast_positions[i]] = empty_row
    }
    // Lunch daypart
    for (let i = 0; i < lunch_positions.length; i++) {
        let empty_row = [];
        for (let j = 0; j < 5; j++) {
            empty_row.push("");
        }
        day_data["Lunch"][lunch_positions[i]] = empty_row
    }
    // Dinner daypart
    for (let i = 0; i < lunch_positions.length; i++) {
        let empty_row = [];
        for (let j = 0; j < 6; j++) {
            empty_row.push("");
        }
        day_data["Dinner"][lunch_positions[i]] = empty_row
    }
}

function admin() {
    for (let i = 0; i < current_user_roles.length; i++) {
        if (current_user_roles[i]["id"] == "rol_UXdCgh8mSSodoA2N") {
            return true;
        }
    }
}
function director() {
    for (let i = 0; i < current_user_roles.length; i++) {
        if (current_user_roles[i]["id"] == "rol_sSZzPonH8hG8acIT") {
            return true;
        }
    }
}
function shift_leader() {
    for (let i = 0; i < current_user_roles.length; i++) {
        if (current_user_roles[i]["id"] == "rol_6yrk2WU9mBC2UZhs") {
            return true;
        }
    }
}

function get_daypart() {
    if (document.getElementById("change_button").innerHTML.split(" ")[2] == "Lunch") {
        return "Breakfast";
    }
    if (document.getElementById("change_button").innerHTML.split(" ")[2] == "Dinner") {
        return "Lunch";
    }
    if (document.getElementById("change_button").innerHTML.split(" ")[2] == "Breakfast") {
        return "Dinner";
    }
}

function load_day_data(date) {
    fetch(URL + "get_day_data", {
        method: "POST",
        body: JSON.stringify({date: date})
    })
    .then(response => response.json())
    .then(data => {
        for (position in breakfast_positions) {
            day_data["Breakfast"][breakfast_positions[position]] = ["", "", "", "", ""]
        }
        for (position in lunch_positions) {
            day_data["Lunch"][lunch_positions[position]] = ["", "", "", "", ""]
            day_data["Dinner"][lunch_positions[position]] = ["", "", "", "", "", ""]
        }

        if (data["Breakfast"] && data["Breakfast"].length > 0) {
            day_data["Breakfast"] = JSON.parse(data["Breakfast"][0]);
        }
        if (data["Lunch"] && data["Lunch"].length > 0) {
            day_data["Lunch"] = JSON.parse(data["Lunch"][0]);
        }
        if (data["Dinner"] && data["Dinner"].length > 0) {
            day_data["Dinner"] = JSON.parse(data["Dinner"][0]);
        }

        reset_info();
        if (data["Leaders"]) {
            leader_data = JSON.parse(data["Leaders"]);
        }
        if (data["Directors"]) {
            directors_oncall = data["Directors"];
        }
        if (data["Truck"]) {
            console.log(data["Truck"])
            truck_leader = data["Truck"]
        }
        if (data["Safes"]) {
            safe_data = JSON.parse(data["Safes"]);
        }
        if (data["ERQA"]) {
            erqa = data["ERQA"];
        }
    })
    .then(_ => {
        load_daypart_data();
    })
}

function load_daypart_data() {
    let data = day_data[get_daypart()];
    let rows = document.getElementsByClassName("row");
    let i = 1;
    var positions;
    if (get_daypart() == "Breakfast") {
        positions = breakfast_positions;
    } else {
        positions = lunch_positions;
    }
    
    for (let position in positions) {
        boxes = rows[i].children
        for (let j = 1; j < 6; j++) {
            if (data[positions[position]])
            boxes[j].value = data[positions[position]][j-1]
        }
        i++;
    }

    let timeinputs = document.getElementsByClassName("timeslot");
    for (let i = 0; i < 4; i++) {
        timeinputs[i].value = leader_data[i][0]
        timeinputs[i].onblur = () => {
            leader_data[i][0] = timeinputs[i].value;
        }
    }
    let leaders = document.getElementsByClassName("leaders");
    for (let i = 0; i < 4; i++) {
        leaders[i].value = leader_data[i][1]
        leaders[i].onblur = () => {
            leader_data[i][1] = leaders[i].value;
        }
    }

    let director = document.getElementById("oncall");
    director.value = directors_oncall;
    director.onblur = () => {
        directors_oncall = director.value;
    }

    let truck = document.getElementById("truck");
    truck.value = truck_leader;
    truck.onblur = () => {
        truck_leader = truck.value;
    }
    
    let safes = document.getElementsByClassName("safe");
    for (let i = 0; i < 4; i++) {
        safes[i].value = safe_data[i]
        safes[i].onblur = () => {
            safe_data[i] = safes[i].value;
        }
    }

    let er = document.getElementById("erqa")
    er.value = erqa;
    er.onblur = () => {
        erqa = er.value;
    }
}

function reset_sheet(text) {
    let suffix = "th";
    if ((selected_day % 10) == 1 && selected_day != 11) { suffix = "st";}
    if ((selected_day % 10) == 2 && selected_day != 12) { suffix = "nd";}
    if ((selected_day % 10) == 3 && selected_day != 13) { suffix = "rd";}
    
    sheet.innerHTML = '<h2 id="weekday">' + selected_weekday + ", " + months[selected_month] + " " + selected_day + suffix + '</h2>';

    let button = document.createElement("button");
    button.id = "change_button";
    button.innerText = text;
    button.style.color = "white";
    button.onclick = () => {
        if (button.innerText == "Switch to Lunch") {
            set_lunch();
            button.innerText = "Switch to Dinner";
        } else if (button.innerText == "Switch to Dinner") {
            set_dinner();
            button.InnerText = "Switch to Breakfast";
        } else {
            set_breakfast();
            button.innerText= "Switch to Lunch";
        }
        load_daypart_data(current_day);
    }
    sheet.append(button);

    let button2 = document.createElement("button");
    button2.id = "submit";
    button2.innerText = "Save Daypart";
    button2.onclick = () => {
        var position_data = "";
        if (get_daypart() == "Breakfast") {
            position_data = breakfast_positions; 
        } else {
            position_data = lunch_positions;
        }

        var date = new Date(selected_year, selected_month, selected_day);
        console.log(date)

        fetch(URL + "save_data", {
            method: "POST",
            body: JSON.stringify({date: date, daypart: get_daypart(), position_data: position_data, people_data: day_data[get_daypart()],
                                  leader_data: leader_data, directors_oncall: directors_oncall, truck_leader: truck_leader, safe_data: safe_data, erqa_leader: erqa
            })
        })
        .then(response => response.json())
        .then(data => {
            if (data["success"]) {
                button2.style.color = '#007000';
                button2.innerHTML = "Saved!";
            }
        })
    }
    sheet.append(button2);

    let button3 = document.createElement("button");
    button3.id = "download";
    button3.innerText = "Download Sheet";
    button3.onclick = () => {
        
        fetch(URL + "generate_sheet", {
            method: "POST",
            body: JSON.stringify({year: selected_year, month: selected_month, day: selected_day, weekday: selected_weekday, leader_data: leader_data, erqa_leader: erqa, safe_data: safe_data, directors: directors_oncall, truck_leader: truck_leader})
        })
        .then(_ => {
            const link = document.createElement("a");
            link.href = "download_sheet";
            link.download = "sheet.pdf";
            document.body.appendChild(link);
            // link.dispatchEvent(
            //     new MouseEvent("click", {
            //         bubbles: true,
            //         cancelable: true,
            //         view: window
            //     })
            // );
            document.body.remove(link);
            window.location.href = "home";
        })
    }
    sheet.append(button3);
}

function set_header(header_titles) {
let header_row = document.createElement("div");
    header_row.className = "row";

    for (let i = 0; i < header_titles.length; i++) {
        let box = document.createElement("div");
        box.className = "box";
        box.innerHTML = header_titles[i];
        header_row.append(box);
    }
    sheet.append(header_row);
}

function populate_rows(positions, num_columns) {
    for (let j = 0; j < positions.length; j++) {
        let row = document.createElement("div");
        
        row.className = "row";
        for (let i = 0; i < num_columns; i++) {
            let box = i != 0 ? document.createElement("input") : document.createElement("div");
            box.className = "box";
            if (i == 0) {
                box.innerHTML = positions[j];
            }
            else {
                box.style.setProperty("--td-background-color", "rgb(50, 50, 50)");
                if (!shift_leader()) {
                    box.readOnly = true;
                }
                box.onblur = () => {
                    day_data[get_daypart()][positions[j]][i - 1] = box.value;
                    document.getElementById("submit").style.color = "#000000";
                    document.getElementById("submit").innerHTML = "Save Daypart";
                }
            }
            row.append(box);
        }
        sheet.append(row);
    }
}

// Different sheet segments
function set_breakfast() {
    reset_sheet("Switch to Lunch");
    let header_titles = ["Breakfast Setup", "6AM", "7AM", "8AM", "9AM", "10AM"]
    set_header(header_titles);
    populate_rows(breakfast_positions, header_titles.length);
    
}

function set_lunch() {
    reset_sheet("Switch to Dinner");
    let header_titles = ["Lunch Setup", "11AM", "12PM", "1PM", "2PM", "3PM"]
    set_header(header_titles);
    populate_rows(lunch_positions, header_titles.length);
}

function set_dinner() {
    reset_sheet("Switch to Breakfast");
    let header_titles = ["Dinner Setup", "4PM", "5PM", "6PM", "7PM", "8PM", "9PM"];
    set_header(header_titles);
    populate_rows(lunch_positions, header_titles.length);
}

clear_day_data()

fetch(URL + "get_user_roles")
.then(response => response.json())
.then(data => {
    current_day = "Monday";
    current_user_roles = data["roles"];
    var date = new Date(selected_year, selected_month, selected_day);
    set_breakfast();
    load_day_data(date);

    let position = document.getElementById("position");
    // Allow editing of input fields depending on user's role
    if (shift_leader()) {
        let boxes = document.getElementsByClassName("box");
        position.innerHTML = "Leader";
        for (let j = 0; j < boxes.length; j++) {
            boxes[j].readOnly = false;
        }
    }

    if (director()) {
        position.innerHTML = "Director";
    }

    if (admin()) {
        let leaders = document.getElementsByClassName("leaders");
        let timeinputs = document.getElementsByClassName("timeslot");
        position.innerHTML = "Admin";
        for (let i = 0; i < 4; i++) {
            leaders[i].readOnly = false;
            timeinputs[i].readOnly = false;
        }
        let director = document.getElementById("oncall");
        director.readOnly = false;

        let truck = document.getElementById("truck");
        truck.readOnly = false;
        
        let safes = document.getElementsByClassName("safe");
        for (let i = 0; i < 4; i++) {
            safes[i].readOnly = false;
        }

        document.getElementById("erqa").readOnly = false;
    }
})

