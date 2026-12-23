# upscale only the frames of the new clip that the edit uses; unused ones repeat the last result
import subprocess as sp,numpy as np,cv2,openvino as ov
U=[(0,3.95),(5.15,8.75),(8.88,10.3),(12.08,14.1),(14.38,28.6)]
c=ov.Core().compile_model('../vid/up.xml','CPU',{'INFERENCE_PRECISION_HINT':'bf16'})
r=sp.Popen('ffmpeg -v error -i in.mp4 -an -vf fps=30,scale=in_color_matrix=bt709,format=bgr24 -f rawvideo -'.split(),stdout=sp.PIPE)
w=sp.Popen('ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r 30 -i - -vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -c:v libx264 -preset ultrafast -g 15 -crf 10 -colorspace bt709 -color_primaries bt709 -color_trc bt709 a_ai.mkv'.split(),stdin=sp.PIPE)
n=k=0;o=None
while True:
    b=r.stdout.read(720*1280*3)
    if len(b)<720*1280*3: break
    if o is None or any(a<=n/30<=z for a,z in U):
        i=np.frombuffer(b,'u1').reshape(1280,720,3)
        o=c((i.transpose(2,0,1)[None,::-1]/255.).astype('f4'))[0][0,::-1].transpose(1,2,0)
        o=cv2.resize((np.clip(o,0,1)*255).round().astype('u1'),(1080,1920),interpolation=cv2.INTER_AREA)
        o=cv2.addWeighted(o,1.35,cv2.GaussianBlur(o,(0,0),1.1),-.35,0); k+=1
        if k%50==0: print(n,k,flush=True)
    w.stdin.write(np.ascontiguousarray(o).tobytes()); n+=1
w.stdin.close(); w.wait(); print('done',n,k,flush=True)
