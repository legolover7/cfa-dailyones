from datetime import datetime
from PIL import Image 
import pygame as pyg
import json
import os
pyg.font.init()

from backend.globals import Globals
from backend.sql import SQLHelper, SQLManager

color_black = (0, 0, 0)
color_white = (255, 255, 255)
font_20 = pyg.font.SysFont("consolas", 20)

CELL_WIDTH, CELL_HEIGHT = 144, 48
SURFACE_WIDTH, SURFACE_HEIGHT = 960, 1320
START_X, START_Y = 80, 40

breakfast_positions = ["Breader", "Machines", "Rotation", "Primary 1", "Primary 2", "Secondary 1", "Secondary 2", "Eggs", "Prep", "Dishes", "Stock/clean"]
lunch_positions = ["Breader", "Machines", "Rotation", "Primary 1", "Setups", "Buns", "Secondary 1", "Secondary 2", "Fries", "Prep", "Dishes", "Stock/clean"]
dinner_positions = ["Breader", "Machines", "Rotation", "Primary 1", "Setups", "Buns", "Secondary 1", "Secondary 2", "Fries", "Prep", "Dishes", "Stock/clean"]

def fill_leader_info(surface: pyg.Surface, month: str, day: str, weekday: str, timestamps: list[str], leaders: list[str]):
    if len(month) == 1:
        month = "0" + month
    if len(day) == 1:
        day = "0" + day
    font_width = font_20.size(f"{weekday} {month}/{day}")[0]
    surface.blit(font_20.render(f"{weekday} {month}/{day}", True, color_black), ((SURFACE_WIDTH - font_width) / 2, 8))

    position_x, position_y = START_X, START_Y
    width, height = SURFACE_WIDTH / 2 - position_x, 200
    pyg.draw.rect(surface, color_black, (position_x, position_y, width, height))
    pyg.draw.rect(surface, color_white, (position_x + 1, position_y + 1, width - 2, height - 2))
    font_width = font_20.size("Leaders in Charge:")[0]
    surface.blit(font_20.render("Leaders in Charge:", True, color_black), (position_x + (width - font_width) / 2, position_y + 6))

    for i in range(len(timestamps)):
        surface.blit(font_20.render(f"{timestamps[i]}: {leaders[i]}", True, color_black), (position_x + 6, position_y + i * 46 + 36))

def fill_assessment_info(surface: pyg.Surface, safes: list[str]):
    position_x, position_y = SURFACE_WIDTH / 2, START_Y
    width, height = SURFACE_WIDTH / 2 - START_X, 200
    pyg.draw.rect(surface, color_black, (position_x, position_y, width, height))
    pyg.draw.rect(surface, color_white, (position_x + 1, position_y + 1, width - 2, height - 2))

    surface.blit(font_20.render("Self Assessments:", True, color_black), (position_x + 6, position_y + 6))
    for i in range(4):
        x = position_x + 6 + (i % 2) * width / 2
        y = position_y + 51 + (i // 2) * height / 3
        surface.blit(font_20.render(safes[i], True, color_black), (x, y))

def fill_waste_info(surface: pyg.Surface):
    position_x, position_y = START_X, START_Y + 200
    width, height = SURFACE_WIDTH / 2 - START_X, 120
    pyg.draw.rect(surface, color_black, (position_x, position_y, width, height))
    pyg.draw.rect(surface, color_white, (position_x + 1, position_y + 1, width - 2, height - 2))
    font_width = font_20.size("EOD Waste Count:")[0]
    surface.blit(font_20.render("EOD Waste Count:", True, color_black), (position_x + (width - font_width) / 2, position_y + 6))

def fill_director_info(surface: pyg.Surface, directors: str, truck_leader):
    position_x, position_y = SURFACE_WIDTH / 2, START_Y + 200
    width, height = SURFACE_WIDTH / 2 - START_X, 120
    pyg.draw.rect(surface, color_black, (position_x, position_y, width, height))
    pyg.draw.rect(surface, color_white, (position_x + 1, position_y + 1, width - 2, height - 2))
    font_width = font_20.size("Directors on Call:")[0]
    surface.blit(font_20.render("Directors on Call:", True, color_black), (position_x + (width - font_width) / 2, position_y + 6))
    surface.blit(font_20.render(directors, True, color_black), (position_x + 30, position_y + 36))

    font_width = font_20.size("Truck Leader:")[0]
    surface.blit(font_20.render("Truck Leader:", True, color_black), (position_x + (width - font_width) / 2, position_y + 66))
    surface.blit(font_20.render(truck_leader, True, color_black), (position_x + 30, position_y + 96))

def fill_transition_info(surface: pyg.Surface):
    position_x, position_y = START_X, START_Y + 320
    width, height = SURFACE_WIDTH / 2 - START_X, 200
    pyg.draw.rect(surface, color_black, (position_x, position_y, width, height))
    pyg.draw.rect(surface, color_white, (position_x + 1, position_y + 1, width - 2, height - 2))
    surface.blit(font_20.render("Midday Transition Leader:", True, color_black), (position_x + 6, position_y + 6))
    surface.blit(font_20.render("Closing Transition Leader:", True, color_black), (position_x + 6, position_y + height / 2))

def fill_zonecleaning_info(surface: pyg.Surface, weekday):
    ZONES = {
        "Monday":       (1, 6),
        "Tuesday":      (2, 5),
        "Wednesday":    (3, 4),
        "Thursday":     (4, 3),
        "Friday":       (5, 2),
        "Saturday":     (6, 1),
    }
    
    position_x, position_y = SURFACE_WIDTH / 2, START_Y + 320
    width, height = SURFACE_WIDTH / 2 - START_X, 200
    pyg.draw.rect(surface, color_black, (position_x, position_y, width, height))
    pyg.draw.rect(surface, color_white, (position_x + 1, position_y + 1, width - 2, height - 2))
    surface.blit(font_20.render("AM Zone Cleaner:", True, color_black), (position_x + 6, position_y + 6))
    surface.blit(font_20.render(f"Zone: {ZONES[weekday][0]}", True, color_black), (position_x + 6, position_y + 50))
    surface.blit(font_20.render("PM Zone Cleaner:", True, color_black), (position_x + 6, position_y + height / 2))
    surface.blit(font_20.render(f"Zone: {ZONES[weekday][1]}", True, color_black), (position_x + 6, position_y + height / 2 + 50))

def fill_travelpath_info(surface: pyg.Surface):
    position_x, position_y = 48, START_Y + 530
    font_width = font_20.size("Travel paths MUST be completed every 2 hours:")[0]
    surface.blit(font_20.render("Travel paths MUST be completed every 2 hours:", True, color_black), (position_x + (SURFACE_WIDTH - START_X * 2 - font_width) / 2, position_y))
    position_y += 80
    
    paths = ["7AM", "9AM", "11AM", "1PM", "3PM", "5PM", "7PM", "CLOSE"]
    line_width, line_spacing = 80, 28
    checkbox_size = 19
    for path in paths:
        pyg.draw.line(surface, color_black, (position_x, position_y - 8), (position_x + line_width, position_y - 8), 2)
        pyg.draw.rect(surface, color_black, (position_x, position_y, checkbox_size, checkbox_size))
        pyg.draw.rect(surface, color_white, (position_x + 1, position_y + 1, checkbox_size - 2, checkbox_size - 2))
        surface.blit(font_20.render(path, True, color_black), (position_x + checkbox_size + 6, position_y))
        position_x += line_width + line_spacing


def fill_breakfast_sheet(surface: pyg.Surface, contents):
    try:
        contents = json.loads(contents[0])
    except IndexError:
        contents = {}
    position_x = 48
    time = 5
    while time < 11:
        position_y = START_Y + 650
        for i in range(len(breakfast_positions) + 1):
            pyg.draw.rect(surface, color_black, (position_x, position_y, CELL_WIDTH, CELL_HEIGHT))
            pyg.draw.rect(surface, color_white, (position_x + 1, position_y + 1, CELL_WIDTH - 2, CELL_HEIGHT - 2))
            if time == 5 and i == 0:
                text_height = font_20.size("Breakfast")[1]
                surface.blit(font_20.render("Breakfast", True, color_black), (position_x + 6, position_y + (CELL_HEIGHT - text_height) / 2 - 2))
            
            elif time == 5 and i > 0:
                text_height = font_20.size(breakfast_positions[i - 1])[1]
                surface.blit(font_20.render(breakfast_positions[i - 1], True, color_black), (position_x + 6, position_y + (CELL_HEIGHT - text_height) / 2))

            elif time > 5 and i == 0:
                text_height = font_20.size(f"{time} AM")[1]
                surface.blit(font_20.render(f"{time} AM", True, color_black), (position_x + 6, position_y + (CELL_HEIGHT - text_height - (6 if i == 0 else 0)) / 2))
            elif contents != {}:
                person = contents[breakfast_positions[i - 1]][time - 6]
                text_height = font_20.size(f"{person}")[1]
                surface.blit(font_20.render(f"{person}", True, color_black), (position_x + 6, position_y + (CELL_HEIGHT - text_height) / 2))

            position_y += (CELL_HEIGHT if i > 0 else CELL_HEIGHT - 12)

        position_x += CELL_WIDTH
        time += 1

def fill_lunch_sheet(surface: pyg.Surface, contents):
    try:
        contents = json.loads(contents[0])
    except IndexError:
        contents = {}
    position_x = 48
    time = 10
    while time < 16:
        position_y = START_Y
        for i in range(len(lunch_positions) + 1):
            pyg.draw.rect(surface, color_black, (position_x, position_y, CELL_WIDTH, CELL_HEIGHT))
            pyg.draw.rect(surface, color_white, (position_x + 1, position_y + 1, CELL_WIDTH - 2, CELL_HEIGHT - 2))
            if time == 10 and i == 0:
                text_height = font_20.size("Lunch")[1]
                surface.blit(font_20.render("Lunch", True, color_black), (position_x + 6, position_y + (CELL_HEIGHT - text_height) / 2 - 2))
            
            elif time == 10 and i > 0:
                text_height = font_20.size(lunch_positions[i - 1])[1]
                surface.blit(font_20.render(lunch_positions[i - 1], True, color_black), (position_x + 6, position_y + (CELL_HEIGHT - text_height) / 2))

            elif time > 10 and i == 0:
                suffix = "AM" if time == 11 else "PM"
                t = time % 13
                if time > 12: t += 1

                text_height = font_20.size(f"{t} {suffix}")[1]
                surface.blit(font_20.render(f"{t} {suffix}", True, color_black), (position_x + 6, position_y + (CELL_HEIGHT - text_height - (6 if i == 0 else 0)) / 2))
            elif contents != {}:
                person = contents[lunch_positions[i - 1]][time - 11]
                text_height = font_20.size(f"{person}")[1]
                surface.blit(font_20.render(f"{person}", True, color_black), (position_x + 6, position_y + (CELL_HEIGHT - text_height) / 2))
            position_y += (CELL_HEIGHT if i > 0 else CELL_HEIGHT - 12)

        position_x += CELL_WIDTH
        time += 1

def fill_dinner_sheet(surface: pyg.Surface, contents, month: str, day: str, weekday: str):
    try:
        contents = json.loads(contents[0])
    except IndexError:
        contents = {}
    
    if len(month) == 1:
        month = "0" + month
    if len(day) == 1:
        day = "0" + day
    font_width = font_20.size(f"{weekday} {month}/{day}")[0]
    
    surface.blit(font_20.render(f"{weekday} {month}/{day}", True, color_black), ((SURFACE_WIDTH - font_width) / 2, 8))
    position_x = 48
    time = 3
    while time < 9:
        position_y = START_Y + 640
        for i in range(len(dinner_positions) + 1):
            pyg.draw.rect(surface, color_black, (position_x, position_y, CELL_WIDTH, CELL_HEIGHT))
            pyg.draw.rect(surface, color_white, (position_x + 1, position_y + 1, CELL_WIDTH - 2, CELL_HEIGHT - 2))
            if time == 3 and i == 0:
                text_height = font_20.size("Dinnner")[1]
                surface.blit(font_20.render("Dinner", True, color_black), (position_x + 6, position_y + (CELL_HEIGHT - text_height) / 2 - 2))
            
            elif time == 3 and i > 0:
                text_height = font_20.size(dinner_positions[i - 1])[1]
                surface.blit(font_20.render(dinner_positions[i - 1], True, color_black), (position_x + 6, position_y + (CELL_HEIGHT - text_height) / 2))

            elif time == 8 and i == 0:
                text_height = font_20.size(f"CLOSING")[1]
                surface.blit(font_20.render(f"CLOSING", True, color_black), (position_x + 6, position_y + (CELL_HEIGHT - text_height - (6 if i == 0 else 0)) / 2))

            elif time > 3 and i == 0:
                text_height = font_20.size(f"{time} PM")[1]
                surface.blit(font_20.render(f"{time} PM", True, color_black), (position_x + 6, position_y + (CELL_HEIGHT - text_height - (6 if i == 0 else 0)) / 2))
            elif contents != {}:
                person = contents[dinner_positions[i - 1]][time - 4]
                text_height = font_20.size(f"{person}")[1]
                surface.blit(font_20.render(f"{person}", True, color_black), (position_x + 6, position_y + (CELL_HEIGHT - text_height) / 2))
            position_y += (CELL_HEIGHT if i > 0 else CELL_HEIGHT - 12)

        position_x += CELL_WIDTH
        time += 1


def fill(year: str, month: str, day: str, weekday: str, timestamps: list[str], leaders: list[str], safes: list[str], directors: str, truck_leader: str):
    front_surface = pyg.Surface((SURFACE_WIDTH, SURFACE_HEIGHT))
    front_surface.fill(color_white)
    back_surface = pyg.Surface((SURFACE_WIDTH, SURFACE_HEIGHT))
    back_surface.fill(color_white)
    
    print("Filling info on front")
    fill_leader_info(front_surface, month, day, weekday, timestamps, leaders)
    fill_assessment_info(front_surface, safes)
    fill_waste_info(front_surface)
    fill_director_info(front_surface, directors, truck_leader)
    fill_transition_info(front_surface)
    fill_zonecleaning_info(front_surface, weekday)
    fill_travelpath_info(front_surface)

    print("Filling sheet front and back")
    sheet_data = Globals.SQL_HELPER.get_daypart_data(Globals.SQL_MANAGER, "04071", f"{year}-{month}-{day}T05:00.000Z")
    if sheet_data == {}:
        sheet_data = {
            "Breakfast": ["{}"],
            "Lunch": ["{}"],
            "Dinner": ["{}"]
        }

    fill_breakfast_sheet(front_surface, sheet_data["Breakfast"])
    fill_lunch_sheet(back_surface, sheet_data["Lunch"])
    fill_dinner_sheet(back_surface, sheet_data["Dinner"], month, day, weekday)

    if not os.path.exists("data/front.png"):
        with open("data/front.png", "x") as file:
            pass
    if not os.path.exists("data/back.png"):
        with open("data/back.png", "x") as file:
            pass

    pyg.image.save(front_surface, "data/front.png")
    pyg.image.save(back_surface, "data/back.png")
    
    print("Combining into PDF")
    images = [Image.open(f) for f in ["data/front.png", "data/back.png"]]

    images[0].save(
        "data/sheet.pdf", "PDF", resolution=100.0, save_all=True, append_images=images[1:]
    )

if __name__ == "__main__":
    timestamps = ["OPEN - 10:30AM", "10:30AM - 2:00PM", "2:00PM - 5:00PM", "5:00PM - CLOSE"]
    fill("2000", "01", "01", "Sunday", timestamps, ["Larry", "Benjamin", "Anabelle", "Anabelle"], ["1. Nancy", "2. Charisse", "3. Grant", "4. Theodore"], "James and Frederick", "Benjamin")