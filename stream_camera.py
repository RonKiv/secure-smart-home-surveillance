import cv2
import time
import subprocess

video_path = "sample_walk.mp4"
rtsp_url = "rtsp://localhost:8554/live_loop"

# Open the video file
cap = cv2.VideoCapture(video_path)
if not cap.isOpened():
    print(f"Error: Could not open video file {video_path}")
    exit()

# Get video properties
width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
fps = int(cap.get(cv2.CAP_PROP_FPS))
if fps == 0: fps = 25

print(f"Starting simulated camera stream: {width}x{height} at {fps} FPS")
print(f"Streaming live to: {rtsp_url}")

# FFmpeg command to broadcast raw video frames as an RTSP live feed stream
command = [
    'ffmpeg',
    '-re',                          # Read input at native frame rate
    '-f', 'rawvideo',
    '-pix_fmt', 'bgr24',
    '-s', f'{width}x{height}',
    '-r', str(fps),
    '-i', '-',                      # Read from stdin pipe
    '-c:v', 'libx264',              # Encode to standard H.264 video
    '-pix_fmt', 'yuv420p',
    '-preset', 'ultrafast',
    '-f', 'rtsp',
    rtsp_url
]

# Launch the stream pipe
proc = subprocess.Popen(command, stdin=subprocess.PIPE)

try:
    while True:
        ret, frame = cap.read()
        if not ret:
            # Loop the video back to the beginning frame if it ends
            cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            continue

        # Write the raw frame array into the streaming channel
        proc.stdin.write(frame.tobytes())
        time.sleep(1 / fps)

except KeyboardInterrupt:
    print("\nStopping camera stream simulation...")
finally:
    cap.release()
    proc.stdin.close()
    proc.wait()