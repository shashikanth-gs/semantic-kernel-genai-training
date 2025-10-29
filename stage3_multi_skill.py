"""
Stage 3 - Multi-Skill Orchestration (Mini Agent)

Objective: Use multiple skills together to achieve a goal.

Use Case: Plan an outdoor event if the weather is good.

Concepts Covered:
- Multiple skills working together (Weather + Calendar)
- Agentic decision flow
- Conditional skill execution based on context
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
        # Mock weather data
        weather_data = {
            "Bengaluru": {"temp": 30, "condition": "sunny"},
            "Mumbai": {"temp": 28, "condition": "humid"},
            "Delhi": {"temp": 35, "condition": "partly cloudy"},
            "Chennai": {"temp": 32, "condition": "hot and sunny"},
            "Kolkata": {"temp": 29, "condition": "rainy"}
        }
        
        data = weather_data.get(location, {"temp": 25, "condition": "pleasant"})
        today = datetime.date.today()
        
        result = f"Weather in {location} on {today}: {data['temp']}°C, {data['condition']}"
        return result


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
        
        result = f"✅ Event '{event_title}' has been added to the calendar for {date}."
        print(f"   [Calendar] {result}")
        return result
    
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


async def main():
    """Main function to demonstrate multi-skill orchestration."""
    print("=" * 60)
    print("Stage 3: Multi-Skill Orchestration (Mini Agent)")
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
    
    # Register both skills
    weather_skill = WeatherSkill()
    calendar_skill = CalendarSkill()
    
    kernel.add_plugin(weather_skill, plugin_name="WeatherSkill")
    kernel.add_plugin(calendar_skill, plugin_name="CalendarSkill")
    
    print("✓ WeatherSkill registered")
    print("✓ CalendarSkill registered")
    
    # Set up for AI-driven function calling
    from semantic_kernel.connectors.ai.open_ai.prompt_execution_settings.azure_chat_prompt_execution_settings import (
        AzureChatPromptExecutionSettings,
    )
    from semantic_kernel.contents import ChatHistory
    
    execution_settings = AzureChatPromptExecutionSettings(
        service_id="azure-gpt",
        max_tokens=1000,
        temperature=0.7,
        function_call_behavior="auto"
    )
    
    chat_service = kernel.get_service(service_id="azure-gpt")
    
    # Example 1: Simple multi-step task
    print("\n" + "=" * 60)
    print("Example 1: Conditional Event Planning")
    print("=" * 60)
    
    chat_history = ChatHistory()
    prompt = "If the weather in Bengaluru is sunny, schedule a picnic at Cubbon Park tomorrow."
    
    print(f"\n💬 User request: '{prompt}'")
    print("\n🤖 AI Agent is working...")
    print("   - Checking weather conditions")
    print("   - Making decision based on weather")
    print("   - Scheduling event if conditions are good\n")
    
    chat_history.add_user_message(prompt)
    
    response = await chat_service.get_chat_message_contents(
        chat_history=chat_history,
        settings=execution_settings,
        kernel=kernel
    )
    
    print(f"\n📥 Agent Response:\n{response[0].content}")
    
    # Example 2: Complex multi-skill task
    print("\n" + "=" * 60)
    print("Example 2: Multi-City Event Planning")
    print("=" * 60)
    
    chat_history2 = ChatHistory()
    prompt2 = (
        "I need to organize outdoor team activities. "
        "Check the weather in Mumbai and Chennai, then schedule team building events "
        "in cities where the weather is good for the next week."
    )
    
    print(f"\n💬 User request: '{prompt2}'")
    print("\n🤖 AI Agent is working...")
    print("   - Analyzing weather in multiple cities")
    print("   - Evaluating suitable locations")
    print("   - Scheduling appropriate events\n")
    
    chat_history2.add_user_message(prompt2)
    
    response2 = await chat_service.get_chat_message_contents(
        chat_history=chat_history2,
        settings=execution_settings,
        kernel=kernel
    )
    
    print(f"\n📥 Agent Response:\n{response2[0].content}")
    
    # Example 3: Show all scheduled events
    print("\n" + "=" * 60)
    print("Example 3: Review Scheduled Events")
    print("=" * 60)
    
    chat_history3 = ChatHistory()
    prompt3 = "Show me all the events that have been scheduled."
    
    print(f"\n💬 User request: '{prompt3}'")
    
    chat_history3.add_user_message(prompt3)
    
    response3 = await chat_service.get_chat_message_contents(
        chat_history=chat_history3,
        settings=execution_settings,
        kernel=kernel
    )
    
    print(f"\n📥 Agent Response:\n{response3[0].content}")
    
    # Example 4: Complex decision making
    print("\n" + "=" * 60)
    print("Example 4: Weather-Based Decision Making")
    print("=" * 60)
    
    chat_history4 = ChatHistory()
    prompt4 = (
        "I want to organize a cricket match this weekend. "
        "Check the weather in Delhi. If it's too hot (above 33°C), "
        "suggest an indoor activity instead and schedule it."
    )
    
    print(f"\n💬 User request: '{prompt4}'")
    print("\n🤖 AI Agent is analyzing conditions and making decisions...\n")
    
    chat_history4.add_user_message(prompt4)
    
    response4 = await chat_service.get_chat_message_contents(
        chat_history=chat_history4,
        settings=execution_settings,
        kernel=kernel
    )
    
    print(f"\n📥 Agent Response:\n{response4[0].content}")
    
    print("\n\n✅ Stage 3 Complete!")
    print("\nKey Takeaways:")
    print("  • Multiple skills can work together seamlessly")
    print("  • AI agent makes intelligent decisions based on data")
    print("  • Conditional logic is handled automatically by the agent")
    print("  • Skills maintain state (like the calendar events list)")
    print("  • Agent orchestrates complex multi-step workflows")


if __name__ == "__main__":
    asyncio.run(main())
