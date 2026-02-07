#!/usr/bin/env python3
"""Simple test script for MCP server"""
import asyncio
import sys

async def test_mcp():
    """Test MCP server communication"""
    process = None
    try:
        # Start MCP server
        process = await asyncio.create_subprocess_exec(
            '/app/auto-mcp-upload/.venv/bin/pdf2zh',
            '--mcp',
            stdin=asyncio.subprocess.PIPE,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )

        print(f"Server PID: {process.pid}")

        # Send initialize request
        request = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {
                "protocolVersion": "2024-11-05",
                "capabilities": {},
                "clientInfo": {
                    "name": "test",
                    "version": "1.0"
                }
            }
        }

        import json
        request_str = json.dumps(request) + "\n"
        print(f"Sending request: {request_str.strip()}")

        process.stdin.write(request_str.encode())
        await process.stdin.drain()

        # Wait for response
        try:
            output = await asyncio.wait_for(process.stdout.readline(), timeout=10)
            print(f"Received response: {output.decode()}")
        except asyncio.TimeoutError:
            print("❌ Timeout waiting for response")

        # Check if process is still running
        if process.returncode is not None:
            print(f"Process exited with code: {process.returncode}")
            stderr = await process.stderr.read()
            if stderr:
                print(f"Stderr: {stderr.decode()}")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        if process:
            process.terminate()
            await process.wait()

if __name__ == "__main__":
    asyncio.run(test_mcp())