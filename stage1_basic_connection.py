"""
Stage 1 - Basic Azure OpenAI Connection via Semantic Kernel

Objective: Get a model running, send prompts, and receive completions.

Concepts Covered:
- Connecting to Azure OpenAI
- System and user prompts
- Semantic Kernel architecture overview (Kernel = orchestrator)
"""

import asyncio
import os
from dotenv import load_dotenv
from semantic_kernel import Kernel
from semantic_kernel.connectors.ai.open_ai import AzureChatCompletion

# Load environment variables
load_dotenv()


async def main():
    """
    Main function to demonstrate basic Azure OpenAI connection.
    """
    print("=" * 60)
    print("Stage 1: Basic Azure OpenAI Connection")
    print("=" * 60)
    
    # Initialize the Kernel (central orchestrator)
    kernel = Kernel()
    
    # Get Azure OpenAI configuration from environment
    endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
    api_key = os.getenv("AZURE_OPENAI_API_KEY")
    deployment_name = os.getenv("AZURE_OPENAI_DEPLOYMENT_NAME", "gpt-4o")
    
    if not endpoint or not api_key:
        print("ERROR: Missing Azure OpenAI credentials!")
        print("Please set AZURE_OPENAI_ENDPOINT and AZURE_OPENAI_API_KEY in .env file")
        return
    
    print(f"\n✓ Connecting to Azure OpenAI...")
    print(f"  Endpoint: {endpoint}")
    print(f"  Deployment: {deployment_name}")
    
    # Add Azure OpenAI service to the kernel
    kernel.add_service(
        AzureChatCompletion(
            service_id="azure-gpt",
            deployment_name=deployment_name,
            endpoint=endpoint,
            api_key=api_key
        )
    )
    
    print("\n✓ Connection established!")
    
    # Get the chat completion service
    chat_service = kernel.get_service(service_id="azure-gpt")
    
    # Send a simple prompt
    prompt = "Write a haiku about AI agents."
    print(f"\n📤 Sending prompt: '{prompt}'")
    print("\n" + "-" * 60)
    
    # Import prompt execution settings for AzureChatCompletion
    from semantic_kernel.connectors.ai.open_ai.prompt_execution_settings.azure_chat_prompt_execution_settings import AzureChatPromptExecutionSettings

    # Create settings object
    settings = AzureChatPromptExecutionSettings(
        service_id="azure-gpt",
        max_tokens=256,
        temperature=0.7
    )

    # Get completion from the model
    response = await chat_service.get_chat_message_contents(
        chat_history=[{"role": "user", "content": prompt}],
        settings=settings
    )

    # Print the response
    print("📥 Response from Azure OpenAI:\n")
    print(response[0].content)
    print("-" * 60)

    # Try another example with a different prompt
    print("\n\n🔄 Trying another example...")
    prompt2 = "Explain what Semantic Kernel is in one sentence."
    print(f"📤 Sending prompt: '{prompt2}'")
    print("\n" + "-" * 60)

    response2 = await chat_service.get_chat_message_contents(
        chat_history=[{"role": "user", "content": prompt2}],
        settings=settings
    )

    print("📥 Response from Azure OpenAI:\n")
    print(response2[0].content)
    print("-" * 60)
    
    print("\n\n✅ Stage 1 Complete!")
    print("\nKey Takeaways:")
    print("  • Kernel acts as the central orchestrator")
    print("  • Services (like Azure OpenAI) are added to the kernel")
    print("  • Chat completions are async operations")
    print("  • You can send any prompt and get intelligent responses")


if __name__ == "__main__":
    # Run the async main function
    asyncio.run(main())
