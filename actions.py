import time
import re
import requests
from datetime import datetime
from rasa_sdk import Action, Tracker
from rasa_sdk.executor import CollectingDispatcher
from typing import Any, Dict, List
from rasa_sdk.events import SlotSet

class ActionTellTime(Action):

    def name(self) -> str:
        return "action_tell_time"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[str, Any]) -> List[Dict[str, Any]]:

        # Simulate delay
        now = datetime.now().strftime("%H:%M:%S")
        dispatcher.utter_message(text=f"The current time is {now}")
        return []

class ActionDoMath(Action):
    def name(self) -> str:
        return "action_do_math"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[str, Any]) -> List[Dict[str, Any]]:

        # Get latest user message
        user_msg = tracker.latest_message.get('text', '')
        
        # Extract numbers and operator using regex
        numbers = list(map(float, re.findall(r"[-+]?\d*\.\d+|\d+", user_msg)))
        if len(numbers) < 2:
            dispatcher.utter_message(text="Please give me at least two numbers to calculate.")
            return []

        if "plus" in user_msg or "+" in user_msg or "add" in user_msg:
            result = numbers[0] + numbers[1]
        elif "minus" in user_msg or "-" in user_msg or "subtract" in user_msg:
            result = numbers[0] - numbers[1]
        elif "multiply" in user_msg or "*" in user_msg or "times" in user_msg:
            result = numbers[0] * numbers[1]
        elif "divide" in user_msg or "/" in user_msg:
            if numbers[1] == 0:
                dispatcher.utter_message(text="I can't divide by zero.")
                return []
            result = numbers[0] / numbers[1]
        else:
            dispatcher.utter_message(text="I couldn't understand the operation.")
            return []

        dispatcher.utter_message(text=f"The result is {result}")
        return []
    
class ActionGetWeather(Action):
    def name(self) -> str:
        return "action_get_weather"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[str, Any]) -> List[Dict[str, Any]]:

        location = tracker.get_slot('location')

        if not location:
            dispatcher.utter_message(text="Please tell me the city you'd like the weather for.")
            return []

        location = location.strip().title()

       
        url = f"https://api.openweathermap.org/data/2.5/weather?q={location}&appid=8b5617c383f89b7cbcf1e4c010732aa2&units=metric"

        try:
            response = requests.get(url)
            data = response.json()
            print(f"API Response: {data}")

            if data.get("cod") != 200:
                dispatcher.utter_message(text=f"Couldn't find weather data for {location}.")
                return []

            temp = data["main"]["temp"]
            desc = data["weather"][0]["description"]

            dispatcher.utter_message(text=f"The weather in {location} is {temp}°C with {desc}.")
        except Exception as e:
            print(f"Error: {e}")
            dispatcher.utter_message(text="Sorry, I couldn't fetch the weather right now.")

        return []
    
class ActionCustomGreet(Action):
    def name(self) -> str:
        return "action_custom_greet"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[str, Any]) -> List[Dict[str, Any]]:

        name = tracker.get_slot("name")

        if name:
            dispatcher.utter_message(response="utter_greet_user")
        else:
            dispatcher.utter_message(response="utter_greet")

        return []