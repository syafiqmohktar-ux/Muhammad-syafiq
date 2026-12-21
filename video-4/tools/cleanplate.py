"""Remove the burned-in 'BERMULA 1 DISEMBER' title from the teaser.
For each frame in [F0,F1] the text band is replaced with the same band from a clean
reference frame, warped onto the current frame with a homography (drone moves)."""
import sys, subprocess, numpy as np, cv2
src, dst, ref_n, F0, F1 = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
W, H = 1920, 1080
X0, X1, Y0, Y1 = 280, 1660, 482, 668   # band to replace
FE = 22                                  # feather px
dec = subprocess.Popen(["ffmpeg","-v","error","-i",src,"-f","rawvideo","-pix_fmt","bgr24","-"],stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r","25","-i","-",
                        "-i",src,"-map","0:v","-map","1:a","-c:v","libx264","-crf","12","-preset","slow","-pix_fmt","yuv420p",
                        "-c:a","copy","-movflags","+faststart",dst],stdin=subprocess.PIPE)
mask = np.zeros((H,W),np.float32); mask[Y0:Y1,X0:X1]=1
mask = cv2.GaussianBlur(mask,(0,0),FE/2.5); mask = np.clip(mask*1.6,0,1)[...,None]
featmask = np.full((H,W),255,np.uint8); featmask[Y0-60:Y1+60,:]=0; featmask[:330,:]=0  # skip band + sky/clouds
orb = cv2.ORB_create(4000); bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
rr=subprocess.run(["ffmpeg","-v","error","-i",src,"-vf",f"select=eq(n\\,{ref_n})","-vsync","0","-frames:v","1","-f","rawvideo","-pix_fmt","bgr24","-"],capture_output=True).stdout
ref=np.frombuffer(rr,np.uint8).reshape(H,W,3).copy(); refkp=orb.detectAndCompute(cv2.cvtColor(ref,cv2.COLOR_BGR2GRAY),featmask)
n=0
while True:
    buf = dec.stdout.read(W*H*3)
    if len(buf)<W*H*3: break
    f = np.frombuffer(buf,np.uint8).reshape(H,W,3).copy()
    if F0<=n<=F1:
        g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY); kp,ds=orb.detectAndCompute(g,featmask)
        m=sorted(bf.match(refkp[1],ds),key=lambda x:x.distance)[:800]
        a=np.float32([refkp[0][x.queryIdx].pt for x in m]); b=np.float32([kp[x.trainIdx].pt for x in m])
        Hm,inl=cv2.findHomography(a,b,cv2.RANSAC,2.0)
        warped=cv2.warpPerspective(ref,Hm,(W,H),flags=cv2.INTER_CUBIC)
        # match exposure of the patch to the current frame around the band
        ring=np.zeros((H,W),bool); ring[Y0-40:Y1+40,X0:X1]=True; ring[Y0:Y1,X0:X1]=False
        gain=(f[ring].reshape(-1,3).mean(0)+1)/(warped[ring].reshape(-1,3).mean(0)+1)
        warped=np.clip(warped*gain,0,255)
        hsv=cv2.cvtColor(f,cv2.COLOR_BGR2HSV)
        org=((hsv[...,0]>=8)&(hsv[...,0]<=24)&(hsv[...,1]>170)&(hsv[...,2]>200)).astype(np.uint8)
        if org.sum()>500:
            # letters were drawn over the orange wipe: close the holes and repaint them orange
            closed=np.zeros_like(org)
            cols=np.nonzero(org[Y0-30:Y1].any(0))[0]
            top=np.full(W,-1); bot=np.full(W,-1)
            for x in cols:
                ys=np.nonzero(org[:,x])[0]; top[x]=ys.min(); bot[x]=ys.max()
            # letters hide the lower edge: take the deepest edge within +-40 px (block steps are wider)
            from scipy.ndimage import maximum_filter1d, minimum_filter1d
            bot2=maximum_filter1d(bot,81); top2=np.where(top>=0,top,10**6); top2=minimum_filter1d(top2,81)
            for x in cols:
                closed[top2[x]:bot2[x]+1,x]=1
            closed[:Y0-20]=org[:Y0-20]
            col=np.median(f[org>0],axis=0)
            fill=(closed>0); fill[:Y0-20]=False   # flat orange block: repaint it whole below the thin top line
            f[fill]=col
            org=closed
        org=cv2.dilate(org,np.ones((5,5),np.uint8)).astype(np.float32)
        org=cv2.GaussianBlur(org,(0,0),1.2)[...,None]
        mk=mask*(1-org)
        f=(warped*mk+f*(1-mk)).astype(np.uint8)
        print(n, int(inl.sum()), np.round(gain,3), file=sys.stderr)
    enc.stdin.write(f.tobytes()); n+=1
enc.stdin.close(); enc.wait()
