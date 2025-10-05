import sys
import os
from google import genai
from google.genai import types
from dotenv import load_dotenv
from config import system_prompt
from functions.get_files_info import *
from functions.call_function import call_function


def main():
    load_dotenv()

    args = sys.argv[1:]

    # Check for verbose flag and remove it from the arguments
    verbose = False
    if "--verbose" in args:
        verbose = True
        args.remove("--verbose")

    if not args:
        print("AI Code Assistant")
        print('\nUsage: python main.py "your prompt here"')
        print('Example: python main.py "How do I build a calculator app?"')
        sys.exit(1)

    api_key = os.environ.get("GEMINI_API_KEY")
    client = genai.Client(api_key=api_key)

    user_prompt = " ".join(args)

    messages = [
        types.Content(role="user", parts=[types.Part(text=user_prompt)]),
    ]

    # Loop with max 20 iterations
    max_iterations = 20
    for iteration in range(max_iterations):
        try:
            if verbose:
                print(f"\n--- Iteration {iteration + 1} ---")

            # Call generate_content and check if it's done
            is_done = generate_content(client, messages, user_prompt, verbose)

            if is_done:
                break
        except Exception as e:
            print(f"Error during iteration {iteration + 1}: {e}")
            break
    else:
        # This executes if the loop completes without breaking
        print("\nWarning: Reached maximum iterations (20) without completion")


def generate_content(client, messages, user_prompt, verbose):
    response = client.models.generate_content(
        model="gemini-2.0-flash-001",
        contents=messages,
        config=types.GenerateContentConfig(
            tools=[available_functions], system_instruction=system_prompt
        ),
    )
    if verbose:
        print(f"User prompt: {user_prompt}")
        print("Prompt tokens:", response.usage_metadata.prompt_token_count)
        print("Response tokens:", response.usage_metadata.candidates_token_count)

    print("Response:")

    # Iterate over each candidate and add its content to messages
    for candidate in response.candidates:
        # Add the model's response to the conversation
        messages.append(candidate.content)

        # Check if the response contains function calls
        has_function_call = False
        for part in candidate.content.parts:
            if part.function_call:
                has_function_call = True
                # Call the function and get the result
                function_call_result = call_function(part.function_call, verbose)

                # Validate the structure
                if (
                    not hasattr(function_call_result, "parts")
                    or len(function_call_result.parts) == 0
                ):
                    raise RuntimeError("Invalid function call result: missing parts")

                if not hasattr(function_call_result.parts[0], "function_response"):
                    raise RuntimeError(
                        "Invalid function call result: missing function_response"
                    )

                if not hasattr(
                    function_call_result.parts[0].function_response, "response"
                ):
                    raise RuntimeError("Invalid function call result: missing response")

                # Print the result if verbose
                if verbose:
                    print(
                        f"-> {function_call_result.parts[0].function_response.response}"
                    )

                # Add the function result to messages
                messages.append(function_call_result)

        # Return True if done (has text), False if needs to continue (had function calls)
        if has_function_call:
            return False  # Continue iterating
        else:
            # No function call, print the final text response
            print(response.text)
            return True  # Done

    return True  # Default: done


if __name__ == "__main__":
    main()
