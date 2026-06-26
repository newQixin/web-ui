from dotenv import load_dotenv
load_dotenv()
import argparse
import logging

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")

def main():
    parser = argparse.ArgumentParser(description="Browser Use WebUI")
    parser.add_argument("--ip", type=str, default="127.0.0.1", help="IP address to bind to")
    parser.add_argument("--port", type=int, default=7788, help="Port to listen on")
    parser.add_argument(
        "--mode", type=str, default="vue",
        choices=["gradio", "vue"],
        help="UI mode: 'gradio' for original Gradio UI, 'vue' for Vue 3 + FastAPI"
    )
    parser.add_argument(
        "--theme", type=str, default="Ocean",
        help="Theme for Gradio mode (ignored in Vue mode)"
    )
    args = parser.parse_args()

    if args.mode == "gradio":
        from src.webui.interface import theme_map, create_ui
        demo = create_ui(theme_name=args.theme)
        demo.queue().launch(server_name=args.ip, server_port=args.port)

    elif args.mode == "vue":
        import uvicorn
        uvicorn.run(
            "src.server.main:app",
            host=args.ip,
            port=args.port,
            log_level="info",
        )


if __name__ == '__main__':
    main()
