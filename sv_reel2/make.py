# python make.py overlay_dir out.mp4 : slow zoom over the original photo + overlay, 20 s, 30 fps
import sys,subprocess as sp,cv2,numpy as np
p=cv2.imread('../sv_banner/photo.jpg'); H,W=p.shape[:2]; N=600; b=1080/W
w=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-framerate','30','-i',sys.argv[1]+'/o%03d.png','-filter_complex',
 '[0]noise=alls=3:allf=t,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[a];[1]scale=out_color_matrix=bt709:out_range=tv,format=yuva420p[o];[a][o]overlay=eof_action=repeat,format=yuv420p',
 '-frames:v',str(N),*'-c:v libx264 -preset fast -crf 15 -maxrate 25M -bufsize 50M -colorspace bt709 -color_primaries bt709 -color_trc bt709 -movflags +faststart'.split(),sys.argv[2]],stdin=sp.PIPE)
src=cv2.GaussianBlur(p,(0,0),.45)
for i in range(N):
    s=b*(1.005+.115*i/(N-1)); cx,cy=.56*W,.44*H   # drift stays on the stack
    fx,fy=.56*1080,.44*1920
    M=np.float32([[s,0,fx-s*cx],[0,s,fy-s*cy]])
    w.stdin.write(cv2.warpAffine(src,M,(1080,1920),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).tobytes())
w.stdin.close(); sys.exit(w.wait())
