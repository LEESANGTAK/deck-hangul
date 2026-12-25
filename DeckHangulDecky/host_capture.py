# Alternative host-side capture if the GStreamer CLI is missing.
import sys, gi
gi.require_version("Gst","1.0")
from gi.repository import Gst
Gst.init(None)
pipe=Gst.parse_launch("pipewiresrc target-object=gamescope do-timestamp=true ! videoconvert ! videoscale ! video/x-raw,format=BGRx,width=1280,height=800,pixel-aspect-ratio=1/1 ! appsink name=frames sync=false max-buffers=1 drop=true")
try:
    pipe.set_state(Gst.State.PLAYING)
    sample=pipe.get_by_name("frames").emit("try-pull-sample",4*Gst.SECOND)
    if not sample: raise RuntimeError("Gamescope stream missing")
    buf=sample.get_buffer()
    sys.stdout.buffer.write(buf.extract_dup(0,buf.get_size()))
finally:
    pipe.set_state(Gst.State.NULL)
