import subprocess
import sys
import time
import socket
import os
from pathlib import Path


def wait_for_port(host: str, port: int, timeout: float = 30.0) -> None:
    """Wait for TCP port to open or timeout"""
    start = time.time()
    while True:
        try:
            with socket.create_connection((host, port), timeout=0.5):
                return
        except OSError:
            if time.time() - start > timeout:
                raise TimeoutError(f"Timeout waiting for {host}:{port}")
            time.sleep(0.2)


def run_tests():
    # MCP服务器配置
    repo_root = Path(__file__).resolve().parent
    host = os.environ.get("MCP_HOST", "127.0.0.1")

    # 构建MCP服务器启动命令（不指定端口，让服务器自动检测）
    server_cmd = [
        sys.executable,
        "src/game_builder_crew/tools/mcp_server.py",
        "--host",
        host,
    ]

    # 如果环境变量明确指定了端口，则使用该端口
    if "MCP_PORT" in os.environ:
        port = int(os.environ["MCP_PORT"])
        server_cmd.extend(["--port", str(port)])
        print(f"📌 Using port from environment: {port}")

    # 启动MCP服务器
    print(f"🚀 Starting MCP server: {' '.join(server_cmd)}")
    server_proc = subprocess.Popen(server_cmd, cwd=str(repo_root))

    try:
        # 等待服务器启动并更新配置
        print(f"⏳ Waiting for MCP server to start...")
        time.sleep(2)

        # 检测实际端口（从 .env 文件读取）
        actual_port = 8750  # 默认端口
        env_file = Path(".env")

        if env_file.exists():
            try:
                with open(env_file, "r", encoding="utf-8") as f:
                    for line in f:
                        if line.strip().startswith("MCP_SERVER_URL="):
                            updated_url = line.strip().split("=", 1)[1].strip('"')
                            if (
                                "://" in updated_url
                                and ":" in updated_url.split("://")[1]
                            ):
                                try:
                                    url_parts = updated_url.split("://")[1].split("/")
                                    host_port = url_parts[0]
                                    if ":" in host_port:
                                        actual_port = int(host_port.split(":")[1])
                                        print(
                                            f"📝 Detected MCP server port from .env: {actual_port}"
                                        )
                                except (ValueError, IndexError):
                                    print(
                                        f"⚠️  Could not parse port from URL: {updated_url}"
                                    )
                            break
            except Exception as e:
                print(f"⚠️  Could not read .env file: {e}")
        else:
            print(f"⚠️  .env file not found, using default port: {actual_port}")

        # 等待实际端口就绪
        print(f"⏳ Waiting for MCP server to be ready at {host}:{actual_port}...")
        wait_for_port(host, actual_port, timeout=30)
        print(f"✅ MCP server is ready at http://{host}:{actual_port}")

        # 更新环境变量确保一致性
        os.environ["MCP_SERVER_URL"] = f"http://{host}:{actual_port}/sse"
        print(f"🔗 Using MCP server URL: {os.environ['MCP_SERVER_URL']}")
        print()

        # 运行测试用例
        test_cases_dir = Path(__file__).parent / "test_cases"
        json_files = list(test_cases_dir.glob("*.json"))

        if not json_files:
            print("No test cases found.")
            return

        print(f"Found {len(json_files)} test files\n")

        for i, json_file in enumerate(json_files, 1):
            print(f"{'='*60}")
            print(f"Test {i}/{len(json_files)}: {json_file.name}")
            print(f"{'='*60}")

            process = subprocess.Popen(
                [
                    sys.executable,
                    "src/game_builder_crew/main.py",
                    "--json",
                    json_file.name,
                ],
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
            )

            # Real-time output
            while True:
                line = process.stdout.readline()
                if not line and process.poll() is not None:
                    break
                if line:
                    print(line, end="")

            retcode = process.poll()
            if retcode != 0:
                print(f"\n✗ [FAIL] {json_file.name} (Exit code: {retcode})")
            else:
                print(f"\n✓ [PASS] {json_file.name}")

    except Exception as e:
        print(f"\n❌ Error during test execution: {e}")
        print("Tests may have been interrupted or failed to connect to MCP server")

    finally:
        # 优雅关闭MCP服务器
        if server_proc and server_proc.poll() is None:
            print("\n🛑 Stopping MCP server...")
            server_proc.terminate()
            try:
                server_proc.wait(timeout=10)
                print("✅ MCP server stopped successfully")
            except subprocess.TimeoutExpired:
                print("⚠️  MCP server did not stop gracefully, forcing termination...")
                server_proc.kill()
                print("🔴 MCP server forcefully terminated")
        print("🎉 Done.")


if __name__ == "__main__":
    run_tests()
