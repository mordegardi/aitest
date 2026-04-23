import argparse
import os

from dotenv import load_dotenv
from google import genai
from google.genai import types

from call_function import available_functions, call_function
from prompts import system_prompt

load_dotenv()


def main():
    api_key = os.environ.get("GEMINI_API_KEY")

    if api_key is None:
        raise RuntimeError("GEMINI_API_KEY not set")

    client = genai.Client(api_key=api_key)

    parser = argparse.ArgumentParser(description="AI Chatbot")

    parser.add_argument("user_prompt", type=str, help="Type a prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")

    args = parser.parse_args()

    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]

    for _ in range(0, 20):
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=messages,
            config=types.GenerateContentConfig(
                system_instruction=system_prompt, tools=[available_functions]
            ),
        )

        if response.usage_metadata is None:
            raise RuntimeError("Request failed")

        prompt_tokens = str(response.usage_metadata.prompt_token_count)
        response_tokens = str(response.usage_metadata.candidates_token_count)

        if args.verbose:
            print(f"User prompt: {args.user_prompt}")
            print(f"Prompt tokens: {prompt_tokens}")
            print(f"Response tokens: {response_tokens}")

        if response.candidates is not None and len(response.candidates) > 0:
            for candidate in response.candidates:
                if candidate.content is not None:
                    messages.append(candidate.content)

        function_responses = []

        if response.function_calls is not None:
            for call in response.function_calls:
                function_call_result = call_function(call, args.verbose)

                function_parts = function_call_result.parts

                if function_parts is None or len(function_parts) == 0:
                    raise Exception("No parts in function call result")

                if function_parts[0].function_response is None:
                    raise Exception("No function response in function call result")

                function_response_part = function_parts[0].function_response.response

                if function_response_part is None:
                    raise Exception("No response in function response")

                function_responses.append(function_parts[0])
                print(f"-> {function_response_part}")
        else:
            print(response.text)
            break

        messages.append(types.Content(role="user", parts=function_responses))


if __name__ == "__main__":
    main()
