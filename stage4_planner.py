"""
Stage 4 - Add a Planner (Agent Behavior)

Objective: Introduce autonomous planning and goal decomposition.

Concepts Covered:
- Using planners for complex tasks
- Automatic goal decomposition
- Multi-step plan execution
- Function selection by the planner
"""

import asyncio
import os
import datetime
from dotenv import load_dotenv
from semantic_kernel import Kernel
from semantic_kernel.connectors.ai.open_ai import AzureChatCompletion
from semantic_kernel.functions import kernel_function

# Load environment variables
load_dotenv()


class WeatherSkill:
    """Weather skill that provides weather information."""
    
    @kernel_function(
        name="get_weather",
        description="Get the current weather for a given location. Returns temperature and conditions."
    )
    def get_weather(self, location: str) -> str:
        """Get weather information for a location."""
        weather_data = {
            "Bengaluru": {"temp": 30, "condition": "sunny"},
            "Mumbai": {"temp": 28, "condition": "humid"},
            "Delhi": {"temp": 35, "condition": "partly cloudy"},
            "Chennai": {"temp": 32, "condition": "hot and sunny"},
            "Kolkata": {"temp": 29, "condition": "rainy"},
            "Hyderabad": {"temp": 31, "condition": "clear"}
        }
        
        data = weather_data.get(location, {"temp": 25, "condition": "pleasant"})
        today = datetime.date.today()
        
        return f"Weather in {location} on {today}: {data['temp']}°C, {data['condition']}"


class CalendarSkill:
    """Calendar skill that manages events."""
    
    def __init__(self):
        self.events = []
    
    @kernel_function(
        name="add_event",
        description="Add an event to the calendar with a title and date"
    )
    async def add_event(self, event_title: str, date: str) -> str:
        """Add an event to the calendar."""
        event = {
            "title": event_title,
            "date": date,
            "created_at": datetime.datetime.now()
        }
        self.events.append(event)
        return f"✅ Event '{event_title}' scheduled for {date}."
    
    @kernel_function(
        name="check_availability",
        description="Check if a specific date is available in the calendar"
    )
    def check_availability(self, date: str) -> str:
        """Check if a date is available."""
        for event in self.events:
            if event['date'] == date:
                return f"Date {date} is already booked with: {event['title']}"
        return f"Date {date} is available."
    
    @kernel_function(
        name="list_events",
        description="List all events in the calendar"
    )
    def list_events(self) -> str:
        """List all calendar events."""
        if not self.events:
            return "No events scheduled."
        
        events_str = "Scheduled Events:\n"
        for i, event in enumerate(self.events, 1):
            events_str += f"{i}. {event['title']} on {event['date']}\n"
        return events_str.strip()


class LocationSkill:
    """Location skill that provides information about cities."""
    
    @kernel_function(
        name="find_nearby_cities",
        description="Find cities near a given location"
    )
    def find_nearby_cities(self, location: str) -> str:
        """Find nearby cities."""
        city_groups = {
            "Bengaluru": ["Mysore", "Hyderabad", "Chennai"],
            "Mumbai": ["Pune", "Nashik", "Goa"],
            "Delhi": ["Jaipur", "Agra", "Chandigarh"],
            "Chennai": ["Bengaluru", "Hyderabad", "Pondicherry"],
            "Kolkata": ["Bhubaneswar", "Patna", "Guwahati"]
        }
        
        nearby = city_groups.get(location, ["Not found"])
        return f"Cities near {location}: {', '.join(nearby)}"


async def main():
    """Main function to demonstrate planner usage."""
    print("=" * 60)
    print("Stage 4: Planner (Autonomous Agent Behavior)")
    print("=" * 60)
    
    # Initialize the Kernel
    kernel = Kernel()
    
    # Get Azure OpenAI configuration
    endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
    api_key = os.getenv("AZURE_OPENAI_API_KEY")
    deployment_name = os.getenv("AZURE_OPENAI_DEPLOYMENT_NAME", "gpt-4o")
    
    if not endpoint or not api_key:
        print("ERROR: Missing Azure OpenAI credentials!")
        return
    
    # Add Azure OpenAI service
    kernel.add_service(
        AzureChatCompletion(
            service_id="azure-gpt",
            deployment_name=deployment_name,
            endpoint=endpoint,
            api_key=api_key
        )
    )
    
    print("\n✓ Azure OpenAI connection established")
    
    # Register all skills
    weather_skill = WeatherSkill()
    calendar_skill = CalendarSkill()
    location_skill = LocationSkill()
    
    kernel.add_plugin(weather_skill, plugin_name="WeatherSkill")
    kernel.add_plugin(calendar_skill, plugin_name="CalendarSkill")
    kernel.add_plugin(location_skill, plugin_name="LocationSkill")
    
    print("✓ WeatherSkill registered")
    print("✓ CalendarSkill registered")
    print("✓ LocationSkill registered")
    
    # Note: Modern Semantic Kernel uses function calling instead of separate planners
    # The AI service itself acts as the planner with function_call_behavior="auto"
    
    from semantic_kernel.connectors.ai.open_ai.prompt_execution_settings.azure_chat_prompt_execution_settings import (
        AzureChatPromptExecutionSettings,
    )
    from semantic_kernel.contents import ChatHistory
    
    # Example 1: Simple planning task
    print("\n" + "=" * 60)
    print("Example 1: Weather-Based Event Planning")
    print("=" * 60)
    
    execution_settings = AzureChatPromptExecutionSettings(
        service_id="azure-gpt",
        max_tokens=1500,
        temperature=0.7,
        function_call_behavior="auto"
    )
    
    chat_service = kernel.get_service(service_id="azure-gpt")
    
    goal = "Check the weather in Bengaluru and if it's sunny, schedule a picnic tomorrow."
    
    print(f"\n🎯 Goal: {goal}")
    print("\n🤖 Planner is decomposing the goal into steps:")
    print("   Step 1: Get weather for Bengaluru")
    print("   Step 2: Analyze weather conditions")
    print("   Step 3: If sunny, schedule picnic event")
    print("\n⚙️  Executing plan...\n")
    
    chat_history = ChatHistory()
    chat_history.add_user_message(goal)
    
    response = await chat_service.get_chat_message_contents(
        chat_history=chat_history,
        settings=execution_settings,
        kernel=kernel
    )
    
    print(f"✅ Plan Execution Result:\n{response[0].content}")
    
    # Example 2: Complex multi-step planning
    print("\n" + "=" * 60)
    print("Example 2: Multi-City Conference Planning")
    print("=" * 60)
    
    goal2 = (
        "I need to organize a tech conference. First, find cities near Bengaluru. "
        "Then check the weather in those cities. Finally, schedule the conference "
        "in the city with the best weather for next Friday."
    )
    
    print(f"\n🎯 Goal: {goal2}")
    print("\n🤖 Planner is creating a multi-step plan:")
    print("   Step 1: Find nearby cities to Bengaluru")
    print("   Step 2: Check weather in each city")
    print("   Step 3: Compare weather conditions")
    print("   Step 4: Select best location")
    print("   Step 5: Schedule conference event")
    print("\n⚙️  Executing complex plan...\n")
    
    chat_history2 = ChatHistory()
    chat_history2.add_user_message(goal2)
    
    response2 = await chat_service.get_chat_message_contents(
        chat_history=chat_history2,
        settings=execution_settings,
        kernel=kernel
    )
    
    print(f"✅ Plan Execution Result:\n{response2[0].content}")
    
    # Example 3: Planning with constraints
    print("\n" + "=" * 60)
    print("Example 3: Constrained Planning")
    print("=" * 60)
    
    # Pre-schedule an event
    await calendar_skill.add_event("Team Meeting", "2025-11-05")
    
    goal3 = (
        "I want to schedule an outdoor workshop. Check availability for November 5th. "
        "If that date is taken, check the weather in Mumbai and schedule it there "
        "for November 6th instead if weather is good."
    )
    
    print(f"\n🎯 Goal: {goal3}")
    print("\n🤖 Planner handling constraints and alternatives:")
    print("   Step 1: Check calendar availability")
    print("   Step 2: If unavailable, find alternative")
    print("   Step 3: Verify weather conditions")
    print("   Step 4: Schedule with new parameters")
    print("\n⚙️  Executing adaptive plan...\n")
    
    chat_history3 = ChatHistory()
    chat_history3.add_user_message(goal3)
    
    response3 = await chat_service.get_chat_message_contents(
        chat_history=chat_history3,
        settings=execution_settings,
        kernel=kernel
    )
    
    print(f"✅ Plan Execution Result:\n{response3[0].content}")
    
    # Example 4: Review all events
    print("\n" + "=" * 60)
    print("Example 4: Summary of All Planned Events")
    print("=" * 60)
    
    chat_history4 = ChatHistory()
    chat_history4.add_user_message("Show me all scheduled events.")
    
    response4 = await chat_service.get_chat_message_contents(
        chat_history=chat_history4,
        settings=execution_settings,
        kernel=kernel
    )
    
    print(f"\n📋 {response4[0].content}")
    
    print("\n\n✅ Stage 4 Complete!")
    print("\nKey Takeaways:")
    print("  • Planners decompose complex goals into actionable steps")
    print("  • Automatic function selection based on goal requirements")
    print("  • Plans adapt to conditions and constraints")
    print("  • Multi-step execution with verification")
    print("  • Agent autonomously decides action sequence")
    print("\nNote: Modern SK uses function calling as the planning mechanism.")


if __name__ == "__main__":
    asyncio.run(main())
