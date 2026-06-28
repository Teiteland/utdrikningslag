#!/usr/bin/env python3
import argparse
from app import create_app

app = create_app()

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Utdrikningslag bildeside')
    parser.add_argument('--host', default='127.0.0.1', help='Host (default: 127.0.0.1)')
    parser.add_argument('--port', type=int, default=5000, help='Port (default: 5000)')
    parser.add_argument('--debug', action='store_true', help='Debug-modus')
    args = parser.parse_args()
    app.run(host=args.host, port=args.port, debug=args.debug)
