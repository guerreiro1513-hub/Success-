"""Retifica a face de cada frasco a partir da foto (homografia). Coordenadas na escala 1126x2000."""
import cv2,numpy as np
K='/tmp/claude-0/s/257402216717/scratchpad/k/'; F=1450/1126
def ret(f,q,w,h,o):
    im=cv2.imread(K+f+'.jpg'); M=cv2.getPerspectiveTransform(np.float32(q)*F,np.float32([[0,0],[w,0],[w,h],[0,h]])); r=cv2.warpPerspective(im,M,(w,h),flags=cv2.INTER_CUBIC); cv2.imwrite(K+'r_'+o+'.png',r); return r
ret('amber_frente',[(180,797),(972,797),(1003,1765),(265,1765)],1000,1290,'amber')
ret('dreams_frente',[(215,765),(1000,815),(990,1790),(245,1690)],1000,1240,'dreams')
ret('givenchy_frente',[(366,1068),(998,1067),(988,1371),(371,1371)],1200,580,'givenchy')
ret('ottoman_frente',[(218,1090),(808,1122),(815,1812),(236,1752)],1000,1150,'ottoman')
ret('perseus_mao',[(240,750),(850,750),(850,1580),(240,1580)],1000,1360,'perseus')
