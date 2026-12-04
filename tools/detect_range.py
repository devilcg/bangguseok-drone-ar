"""How far can a 640x480 analog FPV picture still see a marker? Synthetic estimate (no drone needed).

    python tools/detect_range.py              # 10, 20, 30, 50 cm
    python tools/detect_range.py 50 80 100    # marker sizes in cm
Camera 60 cm above the floor, looking at one floor marker; sensor noise; Gaussian blur stands in for
motion blur. Real cameras differ (fisheye, interlacing, exposure): use it to compare marker sizes.
"""
import numpy as np, cv2, sys
sys.path.insert(0,str(__import__('pathlib').Path(__file__).resolve().parents[1])); import mr_gates as m
W,H=640,480
D=cv2.aruco.getPredefinedDictionary(m.ARUCO)
det=cv2.aruco.ArucoDetector(D,cv2.aruco.DetectorParameters())
rng=np.random.default_rng(0)
def frame(size,dist,hfov,noise,blur):
    K=m.camera_matrix(W,H,hfov)
    cam=np.array([0,-dist,0.6]); f=np.array([0,dist,-0.6]); f/=np.linalg.norm(f)
    x=np.cross(f,[0,0,1.]); x/=np.linalg.norm(x); y=np.cross(f,x); R=np.vstack([x,y,f]); t=-R@cam
    tag=cv2.aruco.generateImageMarker(D,0,300); tag=cv2.copyMakeBorder(tag,50,50,50,50,cv2.BORDER_CONSTANT,value=255)
    s=size/2*400/300; obj=np.array([[-s,s,0],[s,s,0],[s,-s,0],[-s,-s,0]])
    ip,_=cv2.projectPoints(obj,cv2.Rodrigues(R)[0],t,K,None); ip=ip.reshape(4,2)
    Hm=cv2.getPerspectiveTransform(np.float32([[0,0],[400,0],[400,400],[0,400]]),ip.astype(np.float32))
    img=np.full((H,W),110,np.uint8); w=cv2.warpPerspective(tag,Hm,(W,H),flags=cv2.INTER_AREA); mk=cv2.warpPerspective(np.full((400,400),255,np.uint8),Hm,(W,H)); img[mk>0]=w[mk>0]
    if blur: img=cv2.GaussianBlur(img,(0,0),blur)
    img=np.clip(img.astype(float)+rng.normal(0,noise,img.shape),0,255).astype(np.uint8)
    px=np.linalg.norm(ip[1]-ip[0])*300/400
    return img,px
SIZES=[float(a)/100 for a in sys.argv[1:]] or [0.10,0.20,0.30,0.50]
print('camera 60cm high, 640x480, noise sd 8')
for hfov in (150,120):
  for blur,tag in ((0.8,'still'),(2.5,'fast (motion blur)')):
    row=[]
    for size in SIZES:
        best,bpx=0,0
        for dist in np.arange(0.3,6.01,0.1):
            imgpx=[frame(size,dist,hfov,8,blur) for _ in range(3)]
            ok=sum((lambda r: r is not None and 0 in r.ravel())(det.detectMarkers(i)[1]) for i,_ in imgpx)
            if ok>=2: best,bpx=dist,imgpx[0][1]
        row.append('%2dcm %.1fm(%dpx)'%(size*100,best,bpx))
    print('hfov %d %-18s'%(hfov,tag),' | '.join(row))
