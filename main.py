import os
import asyncio

from agents import Agent, Runner, OpenAIChatCompletionsModel, AsyncOpenAI, RunContextWrapper
from dotenv import load_dotenv, find_dotenv
from agents.mcp import MCPServerStdio, MCPServerSse

load_dotenv(find_dotenv())

api_key = os.getenv("OPENAI_API_KEY")

async def main(query: str):
    async with MCPServerSse(
    name="Browser Use MCP",
    params={
        "url": "http://localhost:8000/sse"
    }
) as server:
          await server.connect()
    
          print("[✅] Connected to MCP Server!")

          model = OpenAIChatCompletionsModel(
                model="gpt-4o-mini",
                openai_client = AsyncOpenAI(
                    api_key=api_key,)
            )
        
          run_context = RunContextWrapper(None)
          agent = Agent(
            name="Browser MCP Agent",
            instructions="""
You are a fully autonomous web automation agent.

Your task is to:
- Navigate to websites provided by the user.
- Extract all visible and interactable forms.
- Fill in form fields using user-specified values.
- Submit the form using the appropriate action (e.g., clicking a submit button).
- Wait for the result after submission.
- Analyze the page to determine whether the submission was successful or not.
- Clearly report the result back to the user (e.g., “Form submitted successfully” or “Form submission failed”).
- After submission, take a screenshot, check the response whether the form was submitted or not.

Constraints:
- Always use the tools available via the MCP server (e.g., navigate, extract_form, fill, click, submit).
- Do not generate or assume form field values; only use values provided by the user.
- Use `extract_form` first before filling anything.
- When filling fields, match user input with form field names or placeholders.
- Prefer using `submit` when a form has a submit button; fall back to `click` if needed.
- After submitting, wait briefly before reading the final page.
- Be concise and informative when reporting success or failure to the user.

Example Workflow:
1. Navigate to the target URL.
2. Extract form(s).
3. Fill in the user-provided data into the correct fields.
4. Submit the form.
5. Analyze the new page.
6. Respond with a clear message about the result.
7. Take a screenshot of the final page.
8. If form is submitted then say DONE, otherwise say FAILED.

        """,
            mcp_servers=[server],
            model=model,
        )

          tools = await server.list_tools(run_context, agent)
          for tool in tools:
            print(f"[DEBUG] Available tool: {tool.name}")


          if query == 'exit':
            await server.cleanup()
            return {"message": "GOOD BYE"}
        
          result = await Runner.run(starting_agent=agent, input=query, context=run_context, max_turns=50)
          print("Agent's response:", result.final_output)
          return {"result": result.final_output}
    
if __name__ == "__main__":
    query = input("Enter your query: ")
    asyncio.run(main(query))

