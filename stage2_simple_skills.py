"""
Stage 2 - Simple Skills (Tools without MCP)

Objective: Extend the model with native Python functions as skills.

Concepts Covered:
- Creating Python functions as skills
- Registering skills with the kernel
- Invoking skills directly
- Using AI to call skills based on prompts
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
    """
    A simple weather skill that provides weather information.
    In a real application, this would call an actual weather API.
    """
    
    @kernel_function(
        name="get_weather",
        description="Get the current weather for a given location"
    )
    def get_weather(self, location: str) -> str:
        """
        Get weather information for a location.
        
        Args:
            location: The city or location to get weather for
            
        Returns:
            Weather information as a string
        """
        # Mock weather data (in reality, you'd call a weather API)
        weather_data = {
            "Bengaluru": "30°C and sunny",
            "Mumbai": "28°C and humid",
            "Delhi": "35°C and partly cloudy",
            "Chennai": "32°C and hot",
            "Kolkata": "29°C and rainy"
        }
        
        weather = weather_data.get(location, "25°C and pleasant")
        today = datetime.date.today()
        
        return f"The weather in {location} is {weather} on {today}."


async def main():
    """
    Main function to demonstrate simple skills.
    """
    print("=" * 60)
    print("Stage 2: Simple Skills (Native Functions)")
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
    
    # Register the WeatherSkill
    weather_skill = WeatherSkill()
    kernel.add_plugin(weather_skill, plugin_name="WeatherSkill")
    
    print("✓ WeatherSkill registered with kernel")
    
    # Example 1: Direct skill invocation
    print("\n" + "=" * 60)
    print("Example 1: Direct Skill Invocation")
    print("=" * 60)
    
    location = "Bengaluru"
    print(f"\n📍 Getting weather for {location}...")
    
    # Call the function directly
    result = weather_skill.get_weather(location=location)
    print(f"\n✅ Result: {result}")
    
    # Example 2: Invoke via kernel
    print("\n" + "=" * 60)
    print("Example 2: Invoke Skill via Kernel")
    print("=" * 60)
    
    location = "Mumbai"
    print(f"\n📍 Getting weather for {location} via kernel...")
    
    # Get the function from the kernel
    weather_function = kernel.plugins["WeatherSkill"]["get_weather"]
    result = await kernel.invoke(weather_function, location=location)
    
    print(f"\n✅ Result: {result}")
    
    # Example 3: Let the AI decide to use the skill
    print("\n" + "=" * 60)
    print("Example 3: AI-Driven Skill Invocation")
    print("=" * 60)
    
    # Note: For automatic function calling, we need to enable it
    from semantic_kernel.connectors.ai.open_ai.prompt_execution_settings.azure_chat_prompt_execution_settings import (
        AzureChatPromptExecutionSettings,
    )
    from semantic_kernel.contents import ChatHistory
    from semantic_kernel.functions import KernelArguments
    
    # Create a chat history
    chat_history = ChatHistory()
    
    # Enable function calling
    execution_settings = AzureChatPromptExecutionSettings(
        service_id="azure-gpt",
        max_tokens=500,
        temperature=0.7,
        function_call_behavior="auto"  # Enable automatic function calling
    )
    
    prompt = "What's the weather like in Delhi today?"
    print(f"\n💬 User prompt: '{prompt}'")
    print("\n🤖 AI is analyzing and deciding which skill to use...")
    
    chat_history.add_user_message(prompt)
    
    # Get chat service
    chat_service = kernel.get_service(service_id="azure-gpt")
    
    # Get response with function calling enabled
    response = await chat_service.get_chat_message_contents(
        chat_history=chat_history,
        settings=execution_settings,
        kernel=kernel
    )
    
    print(f"\n📥 AI Response: {response[0].content}")
    
    # Example 4: Multiple locations
    print("\n" + "=" * 60)
    print("Example 4: Query Multiple Locations")
    print("=" * 60)
    
    chat_history2 = ChatHistory()
    prompt2 = "Compare the weather in Bengaluru and Chennai."
    print(f"\n💬 User prompt: '{prompt2}'")
    print("\n🤖 AI is fetching weather data...")
    
    chat_history2.add_user_message(prompt2)
    
    response2 = await chat_service.get_chat_message_contents(
        chat_history=chat_history2,
        settings=execution_settings,
        kernel=kernel
    )
    
    print(f"\n📥 AI Response: {response2[0].content}")
    
    print("\n\n✅ Stage 2 Complete!")
    print("\nKey Takeaways:")
    print("  • Skills are Python functions decorated with @kernel_function")
    print("  • Skills can be invoked directly or via the kernel")
    print("  • AI can automatically select and call appropriate skills")
    print("  • Skills extend the model's capabilities with real-time data")


if __name__ == "__main__":
    asyncio.run(main())
