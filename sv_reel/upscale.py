# AI upscale 720x1280 -> 1080x1920 (75% Real-ESRGAN, 25% source) and wipe the old burned-in captions
import subprocess as sp,numpy as np,cv2,openvino as ov
c=ov.Core().compile_model('up.xml','CPU',{'INFERENCE_PRECISION_HINT':'bf16'})
r=sp.Popen('ffmpeg -v error -i in.mov -vf scale=in_color_matrix=bt709:in_range=full,format=bgr24 -f rawvideo -'.split(),stdout=sp.PIPE)
w=sp.Popen('ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r 30 -i - -vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -c:v libx264 -preset veryfast -crf 9 -colorspace bt709 -color_primaries bt709 -color_trc bt709 bg.mkv'.split(),stdin=sp.PIPE)
n=0
while len(b:=r.stdout.read(720*1280*3))==720*1280*3:
    i=np.frombuffer(b,np.uint8).reshape(1280,720,3)
    y=c((i.transpose(2,0,1)[None,::-1]/255.).astype('f4'))[0][0,::-1].transpose(1,2,0)
    y=cv2.resize((y*255).round().astype('u1'),(1080,1920),interpolation=cv2.INTER_AREA)
    y=cv2.addWeighted(y,.75,cv2.resize(i,(1080,1920),interpolation=cv2.INTER_LANCZOS4),.25,0)
    a,z=176,408; x0,x1=80,1000
    top=cv2.blur(y[a-14:a,x0:x1],(41,14))[7].astype('f4'); bot=cv2.blur(y[z:z+14,x0:x1],(41,14))[7].astype('f4')
    t=np.linspace(0,1,z-a)[:,None,None]
    y[a:z,x0:x1]=(top*(1-t)+bot*t).astype('u1')
    w.stdin.write(y.tobytes()); n+=1
    if n%25==0: print(n,flush=True)
w.stdin.close(); w.wait(); print('done',n)
