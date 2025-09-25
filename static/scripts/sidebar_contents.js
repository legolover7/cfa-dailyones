var sidebar = document.getElementById("sidebar");

var day_dates;
// Get the start date of the current week
var week_start_date = String(new Date().getDate()).padStart(2, '0') - days.indexOf(selected_weekday);

function get_days_in_month() {
    return new Date(selected_year, selected_month + 1, 0).getDate();
} 

function update_dates() {
    // Populate the dates of the days in the current week
    day_dates = [0, 0, 0, 0, 0, 0, new Date()]
    for (let i = 0; i < 6; i++) {
        day_dates[i] = new Date(selected_year, selected_month, week_start_date + i + 1)
    }
}

function update_suffixes() {
    let week_end_date = (week_start_date + 6) % get_days_in_month();
    if (week_end_date == 0) {week_end_date = 1} // Fix months ending on the end of a week?
    start_suffix = "th"
    if ((week_start_date % 10) == 1 && week_start_date != 11) { start_suffix = "st";}
    if ((week_start_date % 10) == 2 && week_start_date != 12) { start_suffix = "nd";}
    if ((week_start_date % 10) == 3 && week_start_date != 13) { start_suffix = "rd";}
    end_suffix = "th"
    if ((week_end_date % 10) == 1 && week_end_date != 11) { end_suffix = "st";}
    if ((week_end_date % 10) == 2 && week_end_date != 12) { end_suffix = "nd";}
    if ((week_end_date % 10) == 3 && week_end_date != 13) { end_suffix = "rd";}
    
    document.getElementById("week_selector").innerHTML = week_start_date + start_suffix + " - " + week_end_date + end_suffix;
    document.getElementById("month").innerHTML = months[selected_month] + " " + selected_year;
}

document.getElementById("nav_week_left").onclick = () => {
    week_start_date -= 7;
    if (week_start_date < 1) {
        selected_month -= 1;
        if (selected_month < 0) {
            selected_month = 11;
            selected_year -= 1;
        }
        week_start_date += get_days_in_month();
    }
    update_dates();
    update_suffixes();
}
document.getElementById("nav_week_right").onclick = () => {
    week_start_date += 7;
    if (week_start_date > get_days_in_month()) {
        week_start_date -= get_days_in_month();
        selected_month += 1;
        if (selected_month > 11) {
            selected_month = 0;
            selected_year += 1;
        }
    }
    update_dates();
    update_suffixes();
}

let week_buttons = document.getElementsByClassName("week_button");
for (let i = 0; i < 7; i++) {
    week_buttons[i].onclick = () => {
        let selected_date = day_dates[i]
        selected_year = selected_date.getFullYear()
        selected_month = selected_date.getMonth()
        selected_day = selected_date.getDate()
        if (week_buttons[i].innerHTML != "Current Day") {
            selected_weekday = week_buttons[i].innerHTML
        } else {
            selected_weekday = days[selected_date.getDay()];
        }

        document.getElementById("change_button").innerHTML = "Switch to Lunch";
        set_breakfast();
        load_day_data(selected_date);
    }
}

document.getElementById("logout").onclick = () => {
    window.location.href = "/logout";
}

update_dates()
update_suffixes();