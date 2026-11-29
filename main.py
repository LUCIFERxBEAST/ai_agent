import json
import os
import sys
import time
from argparse import ArgumentParser

from dotenv import load_dotenv
from openai import APIConnectionError, APIStatusError, OpenAI, RateLimitError

from call_function import available_functions, call_function
from prompt import system_prompt

DEFAULT_MODEL = "openrouter/free"  # pick a specific model with tool support
STATE_CHANGING_TOOLS = {"write_file", "run_python_file"}


def normalize_args(raw: str | None) -> str:
    try:
        return json.dumps(json.loads(raw or "{}"), sort_keys=True)
    except json.JSONDecodeError:
        return raw or ""


def create_with_retry(client: OpenAI, retries: int = 3, **kwargs):
    for attempt in range(retries):
        try:
            return client.chat.completions.create(**kwargs)
        except RateLimitError, APIConnectionError:
            pass
        except APIStatusError as e:
            if e.status_code < 500:
                raise
        if attempt == retries - 1:
            raise RuntimeError("API request failed after retries")
        time.sleep(2**attempt)


def run_agent(
    client: OpenAI,
    system_prompt: str,
    user_prompt: str,
    tools,
    model: str = DEFAULT_MODEL,
    verbose: bool = False,
    max_steps: int = 20,
) -> str | None:
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt},
    ]
    if verbose:
        print("User prompt:", user_prompt)

    seen_calls: set[tuple[str, str]] = set()
    total_prompt = total_completion = 0

    for _ in range(max_steps):
        response = create_with_retry(
            client,
            model=model,
            messages=messages,
            temperature=0,
            tools=tools,
        )
        if response.usage is not None:
            total_prompt += response.usage.prompt_tokens
            total_completion += response.usage.completion_tokens

        message = response.choices[0].message

        assistant_msg = {"role": "assistant", "content": message.content}
        if message.tool_calls:
            assistant_msg["tool_calls"] = [tc.model_dump() for tc in message.tool_calls]
        messages.append(assistant_msg)

        if not message.tool_calls:
            if verbose:
                print(
                    f"Prompt tokens: {total_prompt}, response tokens: {total_completion}"
                )
            return message.content or ""

        for tool_call in message.tool_calls:
            name = tool_call.function.name
            key = (name, normalize_args(tool_call.function.arguments))

            if key in seen_calls:
                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": "Already called with the same arguments and nothing has changed since. "
                        "Use the earlier result, proceed, or give your final answer.",
                    }
                )
                continue

            seen_calls.add(key)
            result_message = call_function(tool_call, verbose)
            if not result_message.get("content"):
                result_message["content"] = "(no output)"
            messages.append(result_message)

            if name in STATE_CHANGING_TOOLS:
                seen_calls.clear()  # state changed, so repeats are legitimate again

            if verbose:
                print(f"-> {result_message['content']}")

    return None


def main() -> None:
    load_dotenv()
    api_key = os.environ.get("OPENROUTER_API_KEY")
    if not api_key:
        sys.exit("Error: OPENROUTER_API_KEY is not set.")

    parser = ArgumentParser(description="Chat-Bot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    parser.add_argument("--model", default=DEFAULT_MODEL)
    parser.add_argument("--max-steps", type=int, default=20)
    args = parser.parse_args()

    client = OpenAI(base_url="https://openrouter.ai/api/v1", api_key=api_key)
    answer = run_agent(
        client=client,
        system_prompt=system_prompt,
        user_prompt=args.user_prompt,
        tools=available_functions,
        model=args.model,
        verbose=args.verbose,
        max_steps=args.max_steps,
    )
    if answer is None:
        sys.exit("Stopped after reaching max steps without a final response.")
    print("Response:", answer)


if __name__ == "__main__":
    main()
