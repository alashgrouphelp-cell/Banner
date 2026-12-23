import torch,torch.nn as nn,torch.nn.functional as F,openvino as ov,numpy as np,cv2,time,sys
print(torch.__version__)
g=torch.load('gen.pth',weights_only=True,map_location='cpu')['params'];w=torch.load('wdn.pth',weights_only=True,map_location='cpu')['params']
import openvino.opset13 as op
P={k:(.5*g[k]+.5*w[k]).numpy().astype('f4') for k in g}
x=op.parameter([1,3,1280,720],np.float32); o=x
for i in range(0,67):
    if i%2==0:
        k=P[f'body.{i}.weight']; o=op.convolution(o,k,[1,1],[1,1],[1,1],[1,1]); o=op.add(o,P[f'body.{i}.bias'].reshape(1,-1,1,1))
    else: o=op.prelu(o,P[f'body.{i}.weight'])
o=op.add(o,op.concat([op.split(x,op.constant(1),3).output(i//16) for i in range(48)],1))
o=op.depth_to_space(o,'depth_first',4)
o=op.avg_pool(o,[2,2],[0,0],[0,0],[2,2],True)
o=op.clamp(o,0.,1.)
ov.save_model(ov.Model([o],[x],'up'),'up.xml')
c=ov.Core().compile_model('up.xml','CPU',{'INFERENCE_PRECISION_HINT':'bf16'})
for n in('f0','f1'):
    i=cv2.imread(n+'.png');x=(i.transpose(2,0,1)[None,::-1]/255.).astype('f4')
    t=time.time();y=c(x)[0];print('sec',time.time()-t)
    y=cv2.resize((y[0,::-1].transpose(1,2,0)*255).round().astype('u1'),(1080,1920),interpolation=cv2.INTER_AREA);l=cv2.resize(i,(1080,1920),interpolation=cv2.INTER_LANCZOS4)
    cv2.imwrite(n+'_c.png',np.hstack([l[700:1500,150:950],y[700:1500,150:950]]))
