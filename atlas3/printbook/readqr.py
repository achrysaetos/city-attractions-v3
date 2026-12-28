"""Read exported page images through the system ZBar QR decoder."""
from ctypes import CDLL, c_void_p as ptr, c_uint, c_ulong, c_int, c_char_p
from ctypes.util import find_library
from PIL import Image

def binding(lib,name,returns,*args):
    f=getattr(lib,name)
    f.restype=returns; f.argtypes=list(args)
    return f

class BarcodeReader:
    def __init__(self):
        lib=CDLL(find_library('zbar') or 'libzbar.so.0')
        self.scan=binding(lib,'zbar_scan_image',c_int,ptr,ptr)
        self.scanner=binding(lib,'zbar_image_scanner_create',ptr)()
        self.destroy_scanner=binding(lib,'zbar_image_scanner_destroy',None,ptr)
        self.cfg=binding(lib,'zbar_image_scanner_set_config',c_int,ptr,c_int,c_int,c_int)
        self.cfg(self.scanner,0,0,0)
        self.cfg(self.scanner,64,0,1)
        self.create=binding(lib,'zbar_image_create',ptr)
        self.destroy=binding(lib,'zbar_image_destroy',None,ptr)
        self.fmt=binding(lib,'zbar_image_set_format',None,ptr,c_ulong)
        self.size=binding(lib,'zbar_image_set_size',None,ptr,c_uint,c_uint)
        self.data=binding(lib,'zbar_image_set_data',None,ptr,ptr,c_ulong,ptr)
        self.first=binding(lib,'zbar_image_first_symbol',ptr,ptr)
        self.next=binding(lib,'zbar_symbol_next',ptr,ptr)
        self.payload=binding(lib,'zbar_symbol_get_data',c_char_p,ptr)
    def decode(self,image):
        q=self.create()
        img=image.convert('L'); buf=img.tobytes()
        self.fmt(q,int.from_bytes(b'Y800','little')); self.size(q,img.width,img.height)
        self.data(q,buf,len(buf),None)
        found=[]
        if self.scan(self.scanner,q)>0:
            sym=self.first(q)
            while sym:
                found.append(self.payload(sym).decode('utf8'))
                sym=self.next(sym)
        self.destroy(q)
        return found
    def close(self):
        self.destroy_scanner(self.scanner)
if __name__=='__main__':
    from bookdata import *
    import fitz
    doc=fitz.open(BOOK)
    meta=json.loads((TEMP/'manifest.json').read_text())
    reader=BarcodeReader()
    for dpi in [144,180,200,240,300]:
        ok=[];issues=[]
        for n,url,x,t,side,modules in meta['qrs']:
            pix=doc[n-1].get_pixmap(dpi=dpi,clip=fitz.Rect(x-1,t-1,x+side+1,t+side+1),colorspace=fitz.csGRAY)
            found=reader.decode(Image.frombytes('L',(pix.width,pix.height),pix.samples))
            if found==[url]:ok.append(n)
            else:issues.append([n,modules,found])
        print(dpi,len(ok),'of',len(meta['qrs']),issues)
    reader.close()

