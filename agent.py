import anyio
from mcp.client.session import ClientSession
from mcp.client.stdio import stdio_client, StdioServerParameters


async def run_agent():
    server = StdioServerParameters(
        command="python",
        args=["weather_mcp_server.py"],
    )

    async with stdio_client(server) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            tools = await session.list_tools()
            print("Available tools:", [t.name for t in tools.tools])

            result = await session.call_tool(
                "get_weather",
                {"city": "London"}
            )

            print("\nAgent final output:")
            print(result.content)


if __name__ == "__main__":
    anyio.run(run_agent)
