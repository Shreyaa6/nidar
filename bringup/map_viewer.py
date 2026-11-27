import json
import math
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import rclpy
from nav_msgs.msg import OccupancyGrid, Path as NavPath
from rclpy.qos import DurabilityPolicy, QoSProfile
from tf2_ros import Buffer, TransformListener

state = {"map": None, "pose": None, "path": []}
lock = threading.Lock()


def update(key, value):
    with lock:
        state[key] = value
        if key == "map":
            state["received"] = time.monotonic()


def receive_map(msg):
    info = msg.info
    update("map", [info.width, info.height, info.resolution,
                   info.origin.position.x, info.origin.position.y, list(msg.data)])


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/state":
            with lock:
                snapshot = dict(state)
            if "received" in snapshot:
                snapshot["age"] = time.monotonic() - snapshot.pop("received")
            body = json.dumps(snapshot).encode()
            content_type = "application/json"
        elif self.path == "/":
            body = Path(__file__).with_name("map_viewer.html").read_bytes()
            content_type = "text/html; charset=utf-8"
        else:
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *_args):
        pass


def main():
    rclpy.init()
    node = rclpy.create_node("airmouse_map_viewer")
    buffer = Buffer()
    listener = TransformListener(buffer, node)

    def receive_pose():
        try:
            transform = buffer.lookup_transform("map", "base_link", rclpy.time.Time()).transform
        except Exception:
            update("pose", None)
            return
        p, q = transform.translation, transform.rotation
        update("pose", [p.x, p.y, math.atan2(2*(q.w*q.z + q.x*q.y), 1-2*(q.y*q.y + q.z*q.z))])

    node.create_subscription(OccupancyGrid, "/map", receive_map,
                             QoSProfile(depth=1, durability=DurabilityPolicy.TRANSIENT_LOCAL))
    node.create_subscription(NavPath, "/plan", lambda msg: update(
        "path", [[p.pose.position.x, p.pose.position.y] for p in msg.poses]), 1)
    node.create_timer(0.25, receive_pose)
    server = ThreadingHTTPServer(("127.0.0.1", 8765), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        rclpy.spin(node)
    finally:
        server.shutdown()
        server.server_close()
        node.destroy_node()


if __name__ == "__main__":
    main()
