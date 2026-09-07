
ReverseEnginner/Stonks/portfolio:     file format elf32-i386


Disassembly of section .text:

0805c800 <.text+0x13784>:
 805c800:	df ff                	(bad)
 805c802:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805c808:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805c80e:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805c814:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805c81a:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805c820:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805c826:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805c82c:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805c832:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805c838:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805c83e:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805c844:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805c84a:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805c850:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805c856:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805c85c:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805c862:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805c868:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805c86e:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805c874:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805c87a:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805c880:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805c886:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805c88c:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805c892:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805c898:	a3 0c 43 06 08       	mov    ds:0x806430c,eax
 805c89d:	a1 0c 43 06 08       	mov    eax,ds:0x806430c
 805c8a2:	89 c0                	mov    eax,eax
 805c8a4:	a3 d0 d3 20 08       	mov    ds:0x820d3d0,eax
 805c8a9:	b8 f0 d3 40 08       	mov    eax,0x840d3f0
 805c8ae:	8b 15 18 d4 40 08    	mov    edx,DWORD PTR ds:0x840d418
 805c8b4:	a3 34 d4 40 08       	mov    ds:0x840d434,eax
 805c8b9:	8b 04 95 30 d4 40 08 	mov    eax,DWORD PTR [edx*4+0x840d430]
 805c8c0:	8b 15 f0 d3 40 08    	mov    edx,DWORD PTR ds:0x840d3f0
 805c8c6:	8b 92 98 ff df ff    	mov    edx,DWORD PTR [edx-0x200068]
 805c8cc:	89 10                	mov    DWORD PTR [eax],edx
 805c8ce:	a1 f0 d3 40 08       	mov    eax,ds:0x840d3f0
 805c8d3:	8b 15 18 d4 40 08    	mov    edx,DWORD PTR ds:0x840d418
 805c8d9:	a3 34 d4 40 08       	mov    ds:0x840d434,eax
 805c8de:	8b 04 95 30 d4 40 08 	mov    eax,DWORD PTR [edx*4+0x840d430]
 805c8e5:	8b 15 d0 d3 20 08    	mov    edx,DWORD PTR ds:0x820d3d0
 805c8eb:	89 10                	mov    DWORD PTR [eax],edx
 805c8ed:	b8 ed c9 05 88       	mov    eax,0x8805c9ed
 805c8f2:	a3 b0 d2 20 08       	mov    ds:0x820d2b0,eax
 805c8f7:	c7 05 b4 d2 20 08 00 	mov    DWORD PTR ds:0x820d2b4,0x80000000
 805c8fe:	00 00 80 
 805c901:	b8 00 00 00 00       	mov    eax,0x0
 805c906:	b9 00 00 00 00       	mov    ecx,0x0
 805c90b:	c7 05 c0 d2 20 08 00 	mov    DWORD PTR ds:0x820d2c0,0x0
 805c912:	00 00 00 
 805c915:	66 a1 b0 d2 20 08    	mov    ax,ds:0x820d2b0
 805c91b:	66 8b 0d b4 d2 20 08 	mov    cx,WORD PTR ds:0x820d2b4
 805c922:	8b 14 85 f0 81 07 08 	mov    edx,DWORD PTR [eax*4+0x80781f0]
 805c929:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 805c92c:	66 8b 0d c2 d2 20 08 	mov    cx,WORD PTR ds:0x820d2c2
 805c933:	8b 14 95 f0 81 07 08 	mov    edx,DWORD PTR [edx*4+0x80781f0]
 805c93a:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 805c93d:	66 89 15 b8 d2 20 08 	mov    WORD PTR ds:0x820d2b8,dx
 805c944:	89 15 c0 d2 20 08    	mov    DWORD PTR ds:0x820d2c0,edx
 805c94a:	66 a1 b2 d2 20 08    	mov    ax,ds:0x820d2b2
 805c950:	66 8b 0d b6 d2 20 08 	mov    cx,WORD PTR ds:0x820d2b6
 805c957:	8b 14 85 f0 81 07 08 	mov    edx,DWORD PTR [eax*4+0x80781f0]
 805c95e:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 805c961:	66 8b 0d c2 d2 20 08 	mov    cx,WORD PTR ds:0x820d2c2
 805c968:	8b 14 95 f0 81 07 08 	mov    edx,DWORD PTR [edx*4+0x80781f0]
 805c96f:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 805c972:	66 89 15 ba d2 20 08 	mov    WORD PTR ds:0x820d2ba,dx
 805c979:	89 15 c0 d2 20 08    	mov    DWORD PTR ds:0x820d2c0,edx
 805c97f:	a1 b8 d2 20 08       	mov    eax,ds:0x820d2b8
 805c984:	89 c0                	mov    eax,eax
 805c986:	a3 d0 d3 20 08       	mov    ds:0x820d3d0,eax
 805c98b:	b8 f0 d3 40 08       	mov    eax,0x840d3f0
 805c990:	8b 15 18 d4 40 08    	mov    edx,DWORD PTR ds:0x840d418
 805c996:	a3 34 d4 40 08       	mov    ds:0x840d434,eax
 805c99b:	8b 04 95 30 d4 40 08 	mov    eax,DWORD PTR [edx*4+0x840d430]
 805c9a2:	8b 15 f0 d3 40 08    	mov    edx,DWORD PTR ds:0x840d3f0
 805c9a8:	8b 92 98 ff df ff    	mov    edx,DWORD PTR [edx-0x200068]
 805c9ae:	89 10                	mov    DWORD PTR [eax],edx
 805c9b0:	a1 f0 d3 40 08       	mov    eax,ds:0x840d3f0
 805c9b5:	8b 15 18 d4 40 08    	mov    edx,DWORD PTR ds:0x840d418
 805c9bb:	a3 34 d4 40 08       	mov    ds:0x840d434,eax
 805c9c0:	8b 04 95 30 d4 40 08 	mov    eax,DWORD PTR [edx*4+0x840d430]
 805c9c7:	8b 15 d0 d3 20 08    	mov    edx,DWORD PTR ds:0x820d3d0
 805c9cd:	89 10                	mov    DWORD PTR [eax],edx
 805c9cf:	8b 25 f0 d3 40 08    	mov    esp,DWORD PTR ds:0x840d3f0
 805c9d5:	c7 05 94 d4 60 08 10 	mov    DWORD PTR ds:0x860d494,0x8049010
 805c9dc:	90 04 08 
 805c9df:	a1 18 d4 40 08       	mov    eax,ds:0x840d418
 805c9e4:	8b 04 85 98 d4 60 08 	mov    eax,DWORD PTR [eax*4+0x860d498]
 805c9eb:	8b 00                	mov    eax,DWORD PTR [eax]
 805c9ed:	a3 00 43 06 08       	mov    ds:0x8064300,eax
 805c9f2:	a1 f0 d3 40 08       	mov    eax,ds:0x840d3f0
 805c9f7:	8b 10                	mov    edx,DWORD PTR [eax]
 805c9f9:	89 15 d0 d3 20 08    	mov    DWORD PTR ds:0x820d3d0,edx
 805c9ff:	b8 f0 d3 40 08       	mov    eax,0x840d3f0
 805ca04:	8b 15 18 d4 40 08    	mov    edx,DWORD PTR ds:0x840d418
 805ca0a:	a3 34 d4 40 08       	mov    ds:0x840d434,eax
 805ca0f:	8b 04 95 30 d4 40 08 	mov    eax,DWORD PTR [edx*4+0x840d430]
 805ca16:	8b 15 f0 d3 40 08    	mov    edx,DWORD PTR ds:0x840d3f0
 805ca1c:	8b 92 a0 ff df ff    	mov    edx,DWORD PTR [edx-0x200060]
 805ca22:	89 10                	mov    DWORD PTR [eax],edx
 805ca24:	8b 15 d0 d3 20 08    	mov    edx,DWORD PTR ds:0x820d3d0
 805ca2a:	89 d0                	mov    eax,edx
 805ca2c:	a1 f0 d3 40 08       	mov    eax,ds:0x840d3f0
 805ca31:	8b 80 a0 ff df ff    	mov    eax,DWORD PTR [eax-0x200060]
 805ca37:	8b 80 a0 ff df ff    	mov    eax,DWORD PTR [eax-0x200060]
 805ca3d:	8b 80 a0 ff df ff    	mov    eax,DWORD PTR [eax-0x200060]
 805ca43:	a3 d0 d3 20 08       	mov    ds:0x820d3d0,eax
 805ca48:	b8 f0 d3 40 08       	mov    eax,0x840d3f0
 805ca4d:	8b 15 18 d4 40 08    	mov    edx,DWORD PTR ds:0x840d418
 805ca53:	a3 34 d4 40 08       	mov    ds:0x840d434,eax
 805ca58:	8b 04 95 30 d4 40 08 	mov    eax,DWORD PTR [edx*4+0x840d430]
 805ca5f:	8b 15 d0 d3 20 08    	mov    edx,DWORD PTR ds:0x820d3d0
 805ca65:	89 10                	mov    DWORD PTR [eax],edx
 805ca67:	a1 00 43 06 08       	mov    eax,ds:0x8064300
 805ca6c:	a3 0c 43 06 08       	mov    ds:0x806430c,eax
 805ca71:	a1 0c 43 06 08       	mov    eax,ds:0x806430c
 805ca76:	a3 0c 43 06 08       	mov    ds:0x806430c,eax
 805ca7b:	c7 05 08 43 06 08 00 	mov    DWORD PTR ds:0x8064308,0x0
 805ca82:	00 00 00 
 805ca85:	a1 0c 43 06 08       	mov    eax,ds:0x806430c
 805ca8a:	8b 15 08 43 06 08    	mov    edx,DWORD PTR ds:0x8064308
 805ca90:	b9 cc cd 05 88       	mov    ecx,0x8805cdcc
 805ca95:	89 0d c0 d3 20 08    	mov    DWORD PTR ds:0x820d3c0,ecx
 805ca9b:	a3 b0 d2 20 08       	mov    ds:0x820d2b0,eax
 805caa0:	89 15 b4 d2 20 08    	mov    DWORD PTR ds:0x820d2b4,edx
 805caa6:	89 15 50 d3 20 08    	mov    DWORD PTR ds:0x820d350,edx
 805caac:	b8 00 00 00 00       	mov    eax,0x0
 805cab1:	b9 00 00 00 00       	mov    ecx,0x0
 805cab6:	c7 05 c0 d2 20 08 01 	mov    DWORD PTR ds:0x820d2c0,0x1
 805cabd:	00 00 00 
 805cac0:	66 a1 b0 d2 20 08    	mov    ax,ds:0x820d2b0
 805cac6:	66 8b 0d b4 d2 20 08 	mov    cx,WORD PTR ds:0x820d2b4
 805cacd:	66 8b 0c 4d 10 83 17 	mov    cx,WORD PTR [ecx*2+0x8178310]
 805cad4:	08 
 805cad5:	8b 14 85 f0 81 07 08 	mov    edx,DWORD PTR [eax*4+0x80781f0]
 805cadc:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 805cadf:	8b 14 95 f0 81 07 08 	mov    edx,DWORD PTR [edx*4+0x80781f0]
 805cae6:	8b 0d c0 d2 20 08    	mov    ecx,DWORD PTR ds:0x820d2c0
 805caec:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 805caef:	66 89 15 b8 d2 20 08 	mov    WORD PTR ds:0x820d2b8,dx
 805caf6:	89 15 be d2 20 08    	mov    DWORD PTR ds:0x820d2be,edx
 805cafc:	66 a1 b2 d2 20 08    	mov    ax,ds:0x820d2b2
 805cb02:	66 8b 0d b6 d2 20 08 	mov    cx,WORD PTR ds:0x820d2b6
 805cb09:	66 8b 0c 4d 10 83 17 	mov    cx,WORD PTR [ecx*2+0x8178310]
 805cb10:	08 
 805cb11:	8b 14 85 f0 81 07 08 	mov    edx,DWORD PTR [eax*4+0x80781f0]
 805cb18:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 805cb1b:	8b 14 95 f0 81 07 08 	mov    edx,DWORD PTR [edx*4+0x80781f0]
 805cb22:	8b 0d c0 d2 20 08    	mov    ecx,DWORD PTR ds:0x820d2c0
 805cb28:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 805cb2b:	66 89 15 ba d2 20 08 	mov    WORD PTR ds:0x820d2ba,dx
 805cb32:	89 15 be d2 20 08    	mov    DWORD PTR ds:0x820d2be,edx
 805cb38:	a1 50 d3 20 08       	mov    eax,ds:0x820d350
 805cb3d:	a3 b4 d2 20 08       	mov    ds:0x820d2b4,eax
 805cb42:	b8 00 00 00 00       	mov    eax,0x0
 805cb47:	a0 c0 d2 20 08       	mov    al,ds:0x820d2c0
 805cb4c:	8a 80 d0 45 06 08    	mov    al,BYTE PTR [eax+0x80645d0]
 805cb52:	a2 bc d3 20 08       	mov    ds:0x820d3bc,al
 805cb57:	a0 bb d2 20 08       	mov    al,ds:0x820d2bb
 805cb5c:	8b 04 85 50 64 06 08 	mov    eax,DWORD PTR [eax*4+0x8066450]
 805cb63:	a2 b4 d3 20 08       	mov    ds:0x820d3b4,al
 805cb68:	b8 00 00 00 00       	mov    eax,0x0
 805cb6d:	ba 00 00 00 00       	mov    edx,0x0
 805cb72:	8a 15 b8 d2 20 08    	mov    dl,BYTE PTR ds:0x820d2b8
 805cb78:	8a 84 02 c0 43 06 08 	mov    al,BYTE PTR [edx+eax*1+0x80643c0]
 805cb7f:	8a 15 b9 d2 20 08    	mov    dl,BYTE PTR ds:0x820d2b9
 805cb85:	8a 84 02 c0 43 06 08 	mov    al,BYTE PTR [edx+eax*1+0x80643c0]
 805cb8c:	8a 15 ba d2 20 08    	mov    dl,BYTE PTR ds:0x820d2ba
 805cb92:	8a 84 02 c0 43 06 08 	mov    al,BYTE PTR [edx+eax*1+0x80643c0]
 805cb99:	8a 15 bb d2 20 08    	mov    dl,BYTE PTR ds:0x820d2bb
 805cb9f:	8a 84 02 c0 43 06 08 	mov    al,BYTE PTR [edx+eax*1+0x80643c0]
 805cba6:	8a 80 d0 45 06 08    	mov    al,BYTE PTR [eax+0x80645d0]
 805cbac:	a2 b0 d3 20 08       	mov    ds:0x820d3b0,al
 805cbb1:	ba 40 d2 20 08       	mov    edx,0x820d240
 805cbb6:	a0 b3 d2 20 08       	mov    al,ds:0x820d2b3
 805cbbb:	8b 04 85 50 64 06 08 	mov    eax,DWORD PTR [eax*4+0x8066450]
 805cbc2:	8b 14 82             	mov    edx,DWORD PTR [edx+eax*4]
 805cbc5:	a0 b7 d2 20 08       	mov    al,ds:0x820d2b7
 805cbca:	8b 04 85 50 64 06 08 	mov    eax,DWORD PTR [eax*4+0x8066450]
 805cbd1:	8b 14 82             	mov    edx,DWORD PTR [edx+eax*4]
 805cbd4:	a0 bb d2 20 08       	mov    al,ds:0x820d2bb
 805cbd9:	8b 04 85 50 64 06 08 	mov    eax,DWORD PTR [eax*4+0x8066450]
 805cbe0:	8b 14 82             	mov    edx,DWORD PTR [edx+eax*4]
 805cbe3:	8b 12                	mov    edx,DWORD PTR [edx]
 805cbe5:	88 15 b8 d3 20 08    	mov    BYTE PTR ds:0x820d3b8,dl
 805cbeb:	a1 b0 d3 20 08       	mov    eax,ds:0x820d3b0
 805cbf0:	8b 04 85 d0 45 06 08 	mov    eax,DWORD PTR [eax*4+0x80645d0]
 805cbf7:	a3 a0 d2 20 08       	mov    ds:0x820d2a0,eax
 805cbfc:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 805cc01:	8b 15 18 d4 40 08    	mov    edx,DWORD PTR ds:0x840d418
 805cc07:	8b 04 85 60 43 06 08 	mov    eax,DWORD PTR [eax*4+0x8064360]
 805cc0e:	8b 04 90             	mov    eax,DWORD PTR [eax+edx*4]
 805cc11:	a3 a0 d2 20 08       	mov    ds:0x820d2a0,eax
 805cc16:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 805cc1b:	8b 04 85 20 d4 40 08 	mov    eax,DWORD PTR [eax*4+0x840d420]
 805cc22:	8b 15 c0 d3 20 08    	mov    edx,DWORD PTR ds:0x820d3c0
 805cc28:	89 10                	mov    DWORD PTR [eax],edx
 805cc2a:	8b 0d a0 d2 20 08    	mov    ecx,DWORD PTR ds:0x820d2a0
 805cc30:	c7 05 34 d4 40 08 50 	mov    DWORD PTR ds:0x840d434,0x860d450
 805cc37:	d4 60 08 
 805cc3a:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805cc41:	8b 15 00 43 06 08    	mov    edx,DWORD PTR ds:0x8064300
 805cc47:	89 10                	mov    DWORD PTR [eax],edx
 805cc49:	8b 15 04 43 06 08    	mov    edx,DWORD PTR ds:0x8064304
 805cc4f:	89 50 04             	mov    DWORD PTR [eax+0x4],edx
 805cc52:	8b 15 08 43 06 08    	mov    edx,DWORD PTR ds:0x8064308
 805cc58:	89 50 08             	mov    DWORD PTR [eax+0x8],edx
 805cc5b:	8b 15 0c 43 06 08    	mov    edx,DWORD PTR ds:0x806430c
 805cc61:	89 50 0c             	mov    DWORD PTR [eax+0xc],edx
 805cc64:	c7 05 34 d4 40 08 60 	mov    DWORD PTR ds:0x840d434,0x860d460
 805cc6b:	d4 60 08 
 805cc6e:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805cc75:	8b 15 10 43 06 08    	mov    edx,DWORD PTR ds:0x8064310
 805cc7b:	89 10                	mov    DWORD PTR [eax],edx
 805cc7d:	8b 15 14 43 06 08    	mov    edx,DWORD PTR ds:0x8064314
 805cc83:	89 50 04             	mov    DWORD PTR [eax+0x4],edx
 805cc86:	8b 15 18 43 06 08    	mov    edx,DWORD PTR ds:0x8064318
 805cc8c:	89 50 08             	mov    DWORD PTR [eax+0x8],edx
 805cc8f:	c7 05 34 d4 40 08 6c 	mov    DWORD PTR ds:0x840d434,0x860d46c
 805cc96:	d4 60 08 
 805cc99:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805cca0:	8b 15 20 43 06 08    	mov    edx,DWORD PTR ds:0x8064320
 805cca6:	89 10                	mov    DWORD PTR [eax],edx
 805cca8:	8b 15 24 43 06 08    	mov    edx,DWORD PTR ds:0x8064324
 805ccae:	89 50 04             	mov    DWORD PTR [eax+0x4],edx
 805ccb1:	8b 15 28 43 06 08    	mov    edx,DWORD PTR ds:0x8064328
 805ccb7:	89 50 08             	mov    DWORD PTR [eax+0x8],edx
 805ccba:	8b 15 2c 43 06 08    	mov    edx,DWORD PTR ds:0x806432c
 805ccc0:	89 50 0c             	mov    DWORD PTR [eax+0xc],edx
 805ccc3:	8b 15 30 43 06 08    	mov    edx,DWORD PTR ds:0x8064330
 805ccc9:	89 50 10             	mov    DWORD PTR [eax+0x10],edx
 805cccc:	8b 15 34 43 06 08    	mov    edx,DWORD PTR ds:0x8064334
 805ccd2:	89 50 14             	mov    DWORD PTR [eax+0x14],edx
 805ccd5:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 805ccda:	8b 04 85 10 d4 40 08 	mov    eax,DWORD PTR [eax*4+0x840d410]
 805cce1:	c7 00 00 00 00 00    	mov    DWORD PTR [eax],0x0
 805cce7:	c7 05 00 43 06 08 01 	mov    DWORD PTR ds:0x8064300,0x1
 805ccee:	00 00 00 
 805ccf1:	b8 8f 24 06 88       	mov    eax,0x8806248f
 805ccf6:	a3 c0 d3 20 08       	mov    ds:0x820d3c0,eax
 805ccfb:	a1 18 d4 40 08       	mov    eax,ds:0x840d418
 805cd00:	8b 04 85 20 d4 40 08 	mov    eax,DWORD PTR [eax*4+0x840d420]
 805cd07:	8b 15 c0 d3 20 08    	mov    edx,DWORD PTR ds:0x820d3c0
 805cd0d:	89 10                	mov    DWORD PTR [eax],edx
 805cd0f:	8b 0d 18 d4 40 08    	mov    ecx,DWORD PTR ds:0x840d418
 805cd15:	c7 05 34 d4 40 08 50 	mov    DWORD PTR ds:0x840d434,0x860d450
 805cd1c:	d4 60 08 
 805cd1f:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805cd26:	8b 15 00 43 06 08    	mov    edx,DWORD PTR ds:0x8064300
 805cd2c:	89 10                	mov    DWORD PTR [eax],edx
 805cd2e:	8b 15 04 43 06 08    	mov    edx,DWORD PTR ds:0x8064304
 805cd34:	89 50 04             	mov    DWORD PTR [eax+0x4],edx
 805cd37:	8b 15 08 43 06 08    	mov    edx,DWORD PTR ds:0x8064308
 805cd3d:	89 50 08             	mov    DWORD PTR [eax+0x8],edx
 805cd40:	8b 15 0c 43 06 08    	mov    edx,DWORD PTR ds:0x806430c
 805cd46:	89 50 0c             	mov    DWORD PTR [eax+0xc],edx
 805cd49:	c7 05 34 d4 40 08 60 	mov    DWORD PTR ds:0x840d434,0x860d460
 805cd50:	d4 60 08 
 805cd53:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805cd5a:	8b 15 10 43 06 08    	mov    edx,DWORD PTR ds:0x8064310
 805cd60:	89 10                	mov    DWORD PTR [eax],edx
 805cd62:	8b 15 14 43 06 08    	mov    edx,DWORD PTR ds:0x8064314
 805cd68:	89 50 04             	mov    DWORD PTR [eax+0x4],edx
 805cd6b:	8b 15 18 43 06 08    	mov    edx,DWORD PTR ds:0x8064318
 805cd71:	89 50 08             	mov    DWORD PTR [eax+0x8],edx
 805cd74:	c7 05 34 d4 40 08 6c 	mov    DWORD PTR ds:0x840d434,0x860d46c
 805cd7b:	d4 60 08 
 805cd7e:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805cd85:	8b 15 20 43 06 08    	mov    edx,DWORD PTR ds:0x8064320
 805cd8b:	89 10                	mov    DWORD PTR [eax],edx
 805cd8d:	8b 15 24 43 06 08    	mov    edx,DWORD PTR ds:0x8064324
 805cd93:	89 50 04             	mov    DWORD PTR [eax+0x4],edx
 805cd96:	8b 15 28 43 06 08    	mov    edx,DWORD PTR ds:0x8064328
 805cd9c:	89 50 08             	mov    DWORD PTR [eax+0x8],edx
 805cd9f:	8b 15 2c 43 06 08    	mov    edx,DWORD PTR ds:0x806432c
 805cda5:	89 50 0c             	mov    DWORD PTR [eax+0xc],edx
 805cda8:	8b 15 30 43 06 08    	mov    edx,DWORD PTR ds:0x8064330
 805cdae:	89 50 10             	mov    DWORD PTR [eax+0x10],edx
 805cdb1:	8b 15 34 43 06 08    	mov    edx,DWORD PTR ds:0x8064334
 805cdb7:	89 50 14             	mov    DWORD PTR [eax+0x14],edx
 805cdba:	a1 18 d4 40 08       	mov    eax,ds:0x840d418
 805cdbf:	8b 04 85 10 d4 40 08 	mov    eax,DWORD PTR [eax*4+0x840d410]
 805cdc6:	c7 00 00 00 00 00    	mov    DWORD PTR [eax],0x0
 805cdcc:	a1 28 d4 40 08       	mov    eax,ds:0x840d428
 805cdd1:	ba cc cd 05 88       	mov    edx,0x8805cdcc
 805cdd6:	a3 b0 d2 20 08       	mov    ds:0x820d2b0,eax
 805cddb:	89 15 b4 d2 20 08    	mov    DWORD PTR ds:0x820d2b4,edx
 805cde1:	b8 00 00 00 00       	mov    eax,0x0
 805cde6:	b9 00 00 00 00       	mov    ecx,0x0
 805cdeb:	ba 00 00 00 00       	mov    edx,0x0
 805cdf0:	a0 b0 d2 20 08       	mov    al,ds:0x820d2b0
 805cdf5:	8b 0c 85 c0 78 06 08 	mov    ecx,DWORD PTR [eax*4+0x80678c0]
 805cdfc:	8a 15 b4 d2 20 08    	mov    dl,BYTE PTR ds:0x820d2b4
 805ce02:	8a 14 11             	mov    dl,BYTE PTR [ecx+edx*1]
 805ce05:	89 15 a0 d2 20 08    	mov    DWORD PTR ds:0x820d2a0,edx
 805ce0b:	a0 b1 d2 20 08       	mov    al,ds:0x820d2b1
 805ce10:	8b 0c 85 c0 78 06 08 	mov    ecx,DWORD PTR [eax*4+0x80678c0]
 805ce17:	8a 15 b5 d2 20 08    	mov    dl,BYTE PTR ds:0x820d2b5
 805ce1d:	8a 14 11             	mov    dl,BYTE PTR [ecx+edx*1]
 805ce20:	89 15 a4 d2 20 08    	mov    DWORD PTR ds:0x820d2a4,edx
 805ce26:	a0 b2 d2 20 08       	mov    al,ds:0x820d2b2
 805ce2b:	8b 0c 85 c0 78 06 08 	mov    ecx,DWORD PTR [eax*4+0x80678c0]
 805ce32:	8a 15 b6 d2 20 08    	mov    dl,BYTE PTR ds:0x820d2b6
 805ce38:	8a 14 11             	mov    dl,BYTE PTR [ecx+edx*1]
 805ce3b:	89 15 a8 d2 20 08    	mov    DWORD PTR ds:0x820d2a8,edx
 805ce41:	a0 b3 d2 20 08       	mov    al,ds:0x820d2b3
 805ce46:	8b 0c 85 c0 78 06 08 	mov    ecx,DWORD PTR [eax*4+0x80678c0]
 805ce4d:	8a 15 b7 d2 20 08    	mov    dl,BYTE PTR ds:0x820d2b7
 805ce53:	8a 14 11             	mov    dl,BYTE PTR [ecx+edx*1]
 805ce56:	89 15 ac d2 20 08    	mov    DWORD PTR ds:0x820d2ac,edx
 805ce5c:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 805ce61:	8b 15 a4 d2 20 08    	mov    edx,DWORD PTR ds:0x820d2a4
 805ce67:	8b 04 85 60 43 06 08 	mov    eax,DWORD PTR [eax*4+0x8064360]
 805ce6e:	8b 04 90             	mov    eax,DWORD PTR [eax+edx*4]
 805ce71:	a3 a0 d2 20 08       	mov    ds:0x820d2a0,eax
 805ce76:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 805ce7b:	8b 15 a8 d2 20 08    	mov    edx,DWORD PTR ds:0x820d2a8
 805ce81:	8b 04 85 60 43 06 08 	mov    eax,DWORD PTR [eax*4+0x8064360]
 805ce88:	8b 04 90             	mov    eax,DWORD PTR [eax+edx*4]
 805ce8b:	a3 a0 d2 20 08       	mov    ds:0x820d2a0,eax
 805ce90:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 805ce95:	8b 15 ac d2 20 08    	mov    edx,DWORD PTR ds:0x820d2ac
 805ce9b:	8b 04 85 60 43 06 08 	mov    eax,DWORD PTR [eax*4+0x8064360]
 805cea2:	8b 04 90             	mov    eax,DWORD PTR [eax+edx*4]
 805cea5:	a3 a0 d2 20 08       	mov    ds:0x820d2a0,eax
 805ceaa:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 805ceaf:	a3 a0 d2 20 08       	mov    ds:0x820d2a0,eax
 805ceb4:	8b 0d a0 d2 20 08    	mov    ecx,DWORD PTR ds:0x820d2a0
 805ceba:	c7 05 34 d4 40 08 00 	mov    DWORD PTR ds:0x840d434,0x8064300
 805cec1:	43 06 08 
 805cec4:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805cecb:	8b 15 50 d4 60 08    	mov    edx,DWORD PTR ds:0x860d450
 805ced1:	89 10                	mov    DWORD PTR [eax],edx
 805ced3:	c7 05 34 d4 40 08 04 	mov    DWORD PTR ds:0x840d434,0x8064304
 805ceda:	43 06 08 
 805cedd:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805cee4:	8b 15 54 d4 60 08    	mov    edx,DWORD PTR ds:0x860d454
 805ceea:	89 10                	mov    DWORD PTR [eax],edx
 805ceec:	c7 05 34 d4 40 08 08 	mov    DWORD PTR ds:0x840d434,0x8064308
 805cef3:	43 06 08 
 805cef6:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805cefd:	8b 15 58 d4 60 08    	mov    edx,DWORD PTR ds:0x860d458
 805cf03:	89 10                	mov    DWORD PTR [eax],edx
 805cf05:	c7 05 34 d4 40 08 0c 	mov    DWORD PTR ds:0x840d434,0x806430c
 805cf0c:	43 06 08 
 805cf0f:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805cf16:	8b 15 5c d4 60 08    	mov    edx,DWORD PTR ds:0x860d45c
 805cf1c:	89 10                	mov    DWORD PTR [eax],edx
 805cf1e:	c7 05 34 d4 40 08 10 	mov    DWORD PTR ds:0x840d434,0x8064310
 805cf25:	43 06 08 
 805cf28:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805cf2f:	8b 15 60 d4 60 08    	mov    edx,DWORD PTR ds:0x860d460
 805cf35:	89 10                	mov    DWORD PTR [eax],edx
 805cf37:	c7 05 34 d4 40 08 14 	mov    DWORD PTR ds:0x840d434,0x8064314
 805cf3e:	43 06 08 
 805cf41:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805cf48:	8b 15 64 d4 60 08    	mov    edx,DWORD PTR ds:0x860d464
 805cf4e:	89 10                	mov    DWORD PTR [eax],edx
 805cf50:	c7 05 34 d4 40 08 18 	mov    DWORD PTR ds:0x840d434,0x8064318
 805cf57:	43 06 08 
 805cf5a:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805cf61:	8b 15 68 d4 60 08    	mov    edx,DWORD PTR ds:0x860d468
 805cf67:	89 10                	mov    DWORD PTR [eax],edx
 805cf69:	c7 05 34 d4 40 08 20 	mov    DWORD PTR ds:0x840d434,0x8064320
 805cf70:	43 06 08 
 805cf73:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805cf7a:	8b 15 6c d4 60 08    	mov    edx,DWORD PTR ds:0x860d46c
 805cf80:	89 10                	mov    DWORD PTR [eax],edx
 805cf82:	8b 15 70 d4 60 08    	mov    edx,DWORD PTR ds:0x860d470
 805cf88:	89 50 04             	mov    DWORD PTR [eax+0x4],edx
 805cf8b:	c7 05 34 d4 40 08 28 	mov    DWORD PTR ds:0x840d434,0x8064328
 805cf92:	43 06 08 
 805cf95:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805cf9c:	8b 15 74 d4 60 08    	mov    edx,DWORD PTR ds:0x860d474
 805cfa2:	89 10                	mov    DWORD PTR [eax],edx
 805cfa4:	8b 15 78 d4 60 08    	mov    edx,DWORD PTR ds:0x860d478
 805cfaa:	89 50 04             	mov    DWORD PTR [eax+0x4],edx
 805cfad:	c7 05 34 d4 40 08 30 	mov    DWORD PTR ds:0x840d434,0x8064330
 805cfb4:	43 06 08 
 805cfb7:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805cfbe:	8b 15 7c d4 60 08    	mov    edx,DWORD PTR ds:0x860d47c
 805cfc4:	89 10                	mov    DWORD PTR [eax],edx
 805cfc6:	8b 15 80 d4 60 08    	mov    edx,DWORD PTR ds:0x860d480
 805cfcc:	89 50 04             	mov    DWORD PTR [eax+0x4],edx
 805cfcf:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 805cfd4:	8b 04 85 10 d4 40 08 	mov    eax,DWORD PTR [eax*4+0x840d410]
 805cfdb:	c7 00 01 00 00 00    	mov    DWORD PTR [eax],0x1
 805cfe1:	a1 f4 d3 40 08       	mov    eax,ds:0x840d3f4
 805cfe6:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805cfec:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805cff2:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805cff8:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805cffe:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805d004:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805d00a:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805d010:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805d016:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805d01c:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805d022:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805d028:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805d02e:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805d034:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805d03a:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805d040:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805d046:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805d04c:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805d052:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805d058:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805d05e:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805d064:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805d06a:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805d070:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805d076:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805d07c:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805d082:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805d088:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805d08e:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805d094:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805d09a:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805d0a0:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805d0a6:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805d0ac:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805d0b2:	a3 0c 43 06 08       	mov    ds:0x806430c,eax
 805d0b7:	a1 0c 43 06 08       	mov    eax,ds:0x806430c
 805d0bc:	89 c0                	mov    eax,eax
 805d0be:	a3 d0 d3 20 08       	mov    ds:0x820d3d0,eax
 805d0c3:	b8 f0 d3 40 08       	mov    eax,0x840d3f0
 805d0c8:	8b 15 18 d4 40 08    	mov    edx,DWORD PTR ds:0x840d418
 805d0ce:	a3 34 d4 40 08       	mov    ds:0x840d434,eax
 805d0d3:	8b 04 95 30 d4 40 08 	mov    eax,DWORD PTR [edx*4+0x840d430]
 805d0da:	8b 15 f0 d3 40 08    	mov    edx,DWORD PTR ds:0x840d3f0
 805d0e0:	8b 92 98 ff df ff    	mov    edx,DWORD PTR [edx-0x200068]
 805d0e6:	89 10                	mov    DWORD PTR [eax],edx
 805d0e8:	a1 f0 d3 40 08       	mov    eax,ds:0x840d3f0
 805d0ed:	8b 15 18 d4 40 08    	mov    edx,DWORD PTR ds:0x840d418
 805d0f3:	a3 34 d4 40 08       	mov    ds:0x840d434,eax
 805d0f8:	8b 04 95 30 d4 40 08 	mov    eax,DWORD PTR [edx*4+0x840d430]
 805d0ff:	8b 15 d0 d3 20 08    	mov    edx,DWORD PTR ds:0x820d3d0
 805d105:	89 10                	mov    DWORD PTR [eax],edx
 805d107:	b8 07 d2 05 88       	mov    eax,0x8805d207
 805d10c:	a3 b0 d2 20 08       	mov    ds:0x820d2b0,eax
 805d111:	c7 05 b4 d2 20 08 00 	mov    DWORD PTR ds:0x820d2b4,0x80000000
 805d118:	00 00 80 
 805d11b:	b8 00 00 00 00       	mov    eax,0x0
 805d120:	b9 00 00 00 00       	mov    ecx,0x0
 805d125:	c7 05 c0 d2 20 08 00 	mov    DWORD PTR ds:0x820d2c0,0x0
 805d12c:	00 00 00 
 805d12f:	66 a1 b0 d2 20 08    	mov    ax,ds:0x820d2b0
 805d135:	66 8b 0d b4 d2 20 08 	mov    cx,WORD PTR ds:0x820d2b4
 805d13c:	8b 14 85 f0 81 07 08 	mov    edx,DWORD PTR [eax*4+0x80781f0]
 805d143:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 805d146:	66 8b 0d c2 d2 20 08 	mov    cx,WORD PTR ds:0x820d2c2
 805d14d:	8b 14 95 f0 81 07 08 	mov    edx,DWORD PTR [edx*4+0x80781f0]
 805d154:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 805d157:	66 89 15 b8 d2 20 08 	mov    WORD PTR ds:0x820d2b8,dx
 805d15e:	89 15 c0 d2 20 08    	mov    DWORD PTR ds:0x820d2c0,edx
 805d164:	66 a1 b2 d2 20 08    	mov    ax,ds:0x820d2b2
 805d16a:	66 8b 0d b6 d2 20 08 	mov    cx,WORD PTR ds:0x820d2b6
 805d171:	8b 14 85 f0 81 07 08 	mov    edx,DWORD PTR [eax*4+0x80781f0]
 805d178:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 805d17b:	66 8b 0d c2 d2 20 08 	mov    cx,WORD PTR ds:0x820d2c2
 805d182:	8b 14 95 f0 81 07 08 	mov    edx,DWORD PTR [edx*4+0x80781f0]
 805d189:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 805d18c:	66 89 15 ba d2 20 08 	mov    WORD PTR ds:0x820d2ba,dx
 805d193:	89 15 c0 d2 20 08    	mov    DWORD PTR ds:0x820d2c0,edx
 805d199:	a1 b8 d2 20 08       	mov    eax,ds:0x820d2b8
 805d19e:	89 c0                	mov    eax,eax
 805d1a0:	a3 d0 d3 20 08       	mov    ds:0x820d3d0,eax
 805d1a5:	b8 f0 d3 40 08       	mov    eax,0x840d3f0
 805d1aa:	8b 15 18 d4 40 08    	mov    edx,DWORD PTR ds:0x840d418
 805d1b0:	a3 34 d4 40 08       	mov    ds:0x840d434,eax
 805d1b5:	8b 04 95 30 d4 40 08 	mov    eax,DWORD PTR [edx*4+0x840d430]
 805d1bc:	8b 15 f0 d3 40 08    	mov    edx,DWORD PTR ds:0x840d3f0
 805d1c2:	8b 92 98 ff df ff    	mov    edx,DWORD PTR [edx-0x200068]
 805d1c8:	89 10                	mov    DWORD PTR [eax],edx
 805d1ca:	a1 f0 d3 40 08       	mov    eax,ds:0x840d3f0
 805d1cf:	8b 15 18 d4 40 08    	mov    edx,DWORD PTR ds:0x840d418
 805d1d5:	a3 34 d4 40 08       	mov    ds:0x840d434,eax
 805d1da:	8b 04 95 30 d4 40 08 	mov    eax,DWORD PTR [edx*4+0x840d430]
 805d1e1:	8b 15 d0 d3 20 08    	mov    edx,DWORD PTR ds:0x820d3d0
 805d1e7:	89 10                	mov    DWORD PTR [eax],edx
 805d1e9:	8b 25 f0 d3 40 08    	mov    esp,DWORD PTR ds:0x840d3f0
 805d1ef:	c7 05 94 d4 60 08 40 	mov    DWORD PTR ds:0x860d494,0x8049040
 805d1f6:	90 04 08 
 805d1f9:	a1 18 d4 40 08       	mov    eax,ds:0x840d418
 805d1fe:	8b 04 85 98 d4 60 08 	mov    eax,DWORD PTR [eax*4+0x860d498]
 805d205:	8b 00                	mov    eax,DWORD PTR [eax]
 805d207:	a3 00 43 06 08       	mov    ds:0x8064300,eax
 805d20c:	a1 f0 d3 40 08       	mov    eax,ds:0x840d3f0
 805d211:	8b 10                	mov    edx,DWORD PTR [eax]
 805d213:	89 15 d0 d3 20 08    	mov    DWORD PTR ds:0x820d3d0,edx
 805d219:	b8 f0 d3 40 08       	mov    eax,0x840d3f0
 805d21e:	8b 15 18 d4 40 08    	mov    edx,DWORD PTR ds:0x840d418
 805d224:	a3 34 d4 40 08       	mov    ds:0x840d434,eax
 805d229:	8b 04 95 30 d4 40 08 	mov    eax,DWORD PTR [edx*4+0x840d430]
 805d230:	8b 15 f0 d3 40 08    	mov    edx,DWORD PTR ds:0x840d3f0
 805d236:	8b 92 a0 ff df ff    	mov    edx,DWORD PTR [edx-0x200060]
 805d23c:	89 10                	mov    DWORD PTR [eax],edx
 805d23e:	8b 15 d0 d3 20 08    	mov    edx,DWORD PTR ds:0x820d3d0
 805d244:	89 d0                	mov    eax,edx
 805d246:	a1 f0 d3 40 08       	mov    eax,ds:0x840d3f0
 805d24b:	8b 80 a0 ff df ff    	mov    eax,DWORD PTR [eax-0x200060]
 805d251:	a3 d0 d3 20 08       	mov    ds:0x820d3d0,eax
 805d256:	b8 f0 d3 40 08       	mov    eax,0x840d3f0
 805d25b:	8b 15 18 d4 40 08    	mov    edx,DWORD PTR ds:0x840d418
 805d261:	a3 34 d4 40 08       	mov    ds:0x840d434,eax
 805d266:	8b 04 95 30 d4 40 08 	mov    eax,DWORD PTR [edx*4+0x840d430]
 805d26d:	8b 15 d0 d3 20 08    	mov    edx,DWORD PTR ds:0x820d3d0
 805d273:	89 10                	mov    DWORD PTR [eax],edx
 805d275:	a1 00 43 06 08       	mov    eax,ds:0x8064300
 805d27a:	a3 0c 43 06 08       	mov    ds:0x806430c,eax
 805d27f:	a1 0c 43 06 08       	mov    eax,ds:0x806430c
 805d284:	a3 0c 43 06 08       	mov    ds:0x806430c,eax
 805d289:	a1 f4 d3 40 08       	mov    eax,ds:0x840d3f4
 805d28e:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805d294:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805d29a:	8b 15 18 d4 40 08    	mov    edx,DWORD PTR ds:0x840d418
 805d2a0:	a3 34 d4 40 08       	mov    ds:0x840d434,eax
 805d2a5:	8b 04 95 30 d4 40 08 	mov    eax,DWORD PTR [edx*4+0x840d430]
 805d2ac:	8b 15 0c 43 06 08    	mov    edx,DWORD PTR ds:0x806430c
 805d2b2:	89 10                	mov    DWORD PTR [eax],edx
 805d2b4:	b8 51 d8 05 88       	mov    eax,0x8805d851
 805d2b9:	a3 c0 d3 20 08       	mov    ds:0x820d3c0,eax
 805d2be:	a1 18 d4 40 08       	mov    eax,ds:0x840d418
 805d2c3:	8b 04 85 20 d4 40 08 	mov    eax,DWORD PTR [eax*4+0x840d420]
 805d2ca:	8b 15 c0 d3 20 08    	mov    edx,DWORD PTR ds:0x820d3c0
 805d2d0:	89 10                	mov    DWORD PTR [eax],edx
 805d2d2:	8b 0d 18 d4 40 08    	mov    ecx,DWORD PTR ds:0x840d418
 805d2d8:	c7 05 34 d4 40 08 50 	mov    DWORD PTR ds:0x840d434,0x860d450
 805d2df:	d4 60 08 
 805d2e2:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805d2e9:	8b 15 00 43 06 08    	mov    edx,DWORD PTR ds:0x8064300
 805d2ef:	89 10                	mov    DWORD PTR [eax],edx
 805d2f1:	8b 15 04 43 06 08    	mov    edx,DWORD PTR ds:0x8064304
 805d2f7:	89 50 04             	mov    DWORD PTR [eax+0x4],edx
 805d2fa:	8b 15 08 43 06 08    	mov    edx,DWORD PTR ds:0x8064308
 805d300:	89 50 08             	mov    DWORD PTR [eax+0x8],edx
 805d303:	8b 15 0c 43 06 08    	mov    edx,DWORD PTR ds:0x806430c
 805d309:	89 50 0c             	mov    DWORD PTR [eax+0xc],edx
 805d30c:	c7 05 34 d4 40 08 60 	mov    DWORD PTR ds:0x840d434,0x860d460
 805d313:	d4 60 08 
 805d316:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805d31d:	8b 15 10 43 06 08    	mov    edx,DWORD PTR ds:0x8064310
 805d323:	89 10                	mov    DWORD PTR [eax],edx
 805d325:	8b 15 14 43 06 08    	mov    edx,DWORD PTR ds:0x8064314
 805d32b:	89 50 04             	mov    DWORD PTR [eax+0x4],edx
 805d32e:	8b 15 18 43 06 08    	mov    edx,DWORD PTR ds:0x8064318
 805d334:	89 50 08             	mov    DWORD PTR [eax+0x8],edx
 805d337:	c7 05 34 d4 40 08 6c 	mov    DWORD PTR ds:0x840d434,0x860d46c
 805d33e:	d4 60 08 
 805d341:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805d348:	8b 15 20 43 06 08    	mov    edx,DWORD PTR ds:0x8064320
 805d34e:	89 10                	mov    DWORD PTR [eax],edx
 805d350:	8b 15 24 43 06 08    	mov    edx,DWORD PTR ds:0x8064324
 805d356:	89 50 04             	mov    DWORD PTR [eax+0x4],edx
 805d359:	8b 15 28 43 06 08    	mov    edx,DWORD PTR ds:0x8064328
 805d35f:	89 50 08             	mov    DWORD PTR [eax+0x8],edx
 805d362:	8b 15 2c 43 06 08    	mov    edx,DWORD PTR ds:0x806432c
 805d368:	89 50 0c             	mov    DWORD PTR [eax+0xc],edx
 805d36b:	8b 15 30 43 06 08    	mov    edx,DWORD PTR ds:0x8064330
 805d371:	89 50 10             	mov    DWORD PTR [eax+0x10],edx
 805d374:	8b 15 34 43 06 08    	mov    edx,DWORD PTR ds:0x8064334
 805d37a:	89 50 14             	mov    DWORD PTR [eax+0x14],edx
 805d37d:	a1 18 d4 40 08       	mov    eax,ds:0x840d418
 805d382:	8b 04 85 10 d4 40 08 	mov    eax,DWORD PTR [eax*4+0x840d410]
 805d389:	c7 00 00 00 00 00    	mov    DWORD PTR [eax],0x0
 805d38f:	a1 28 d4 40 08       	mov    eax,ds:0x840d428
 805d394:	ba 8f d3 05 88       	mov    edx,0x8805d38f
 805d399:	a3 b0 d2 20 08       	mov    ds:0x820d2b0,eax
 805d39e:	89 15 b4 d2 20 08    	mov    DWORD PTR ds:0x820d2b4,edx
 805d3a4:	b8 00 00 00 00       	mov    eax,0x0
 805d3a9:	b9 00 00 00 00       	mov    ecx,0x0
 805d3ae:	ba 00 00 00 00       	mov    edx,0x0
 805d3b3:	a0 b0 d2 20 08       	mov    al,ds:0x820d2b0
 805d3b8:	8b 0c 85 c0 78 06 08 	mov    ecx,DWORD PTR [eax*4+0x80678c0]
 805d3bf:	8a 15 b4 d2 20 08    	mov    dl,BYTE PTR ds:0x820d2b4
 805d3c5:	8a 14 11             	mov    dl,BYTE PTR [ecx+edx*1]
 805d3c8:	89 15 a0 d2 20 08    	mov    DWORD PTR ds:0x820d2a0,edx
 805d3ce:	a0 b1 d2 20 08       	mov    al,ds:0x820d2b1
 805d3d3:	8b 0c 85 c0 78 06 08 	mov    ecx,DWORD PTR [eax*4+0x80678c0]
 805d3da:	8a 15 b5 d2 20 08    	mov    dl,BYTE PTR ds:0x820d2b5
 805d3e0:	8a 14 11             	mov    dl,BYTE PTR [ecx+edx*1]
 805d3e3:	89 15 a4 d2 20 08    	mov    DWORD PTR ds:0x820d2a4,edx
 805d3e9:	a0 b2 d2 20 08       	mov    al,ds:0x820d2b2
 805d3ee:	8b 0c 85 c0 78 06 08 	mov    ecx,DWORD PTR [eax*4+0x80678c0]
 805d3f5:	8a 15 b6 d2 20 08    	mov    dl,BYTE PTR ds:0x820d2b6
 805d3fb:	8a 14 11             	mov    dl,BYTE PTR [ecx+edx*1]
 805d3fe:	89 15 a8 d2 20 08    	mov    DWORD PTR ds:0x820d2a8,edx
 805d404:	a0 b3 d2 20 08       	mov    al,ds:0x820d2b3
 805d409:	8b 0c 85 c0 78 06 08 	mov    ecx,DWORD PTR [eax*4+0x80678c0]
 805d410:	8a 15 b7 d2 20 08    	mov    dl,BYTE PTR ds:0x820d2b7
 805d416:	8a 14 11             	mov    dl,BYTE PTR [ecx+edx*1]
 805d419:	89 15 ac d2 20 08    	mov    DWORD PTR ds:0x820d2ac,edx
 805d41f:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 805d424:	8b 15 a4 d2 20 08    	mov    edx,DWORD PTR ds:0x820d2a4
 805d42a:	8b 04 85 60 43 06 08 	mov    eax,DWORD PTR [eax*4+0x8064360]
 805d431:	8b 04 90             	mov    eax,DWORD PTR [eax+edx*4]
 805d434:	a3 a0 d2 20 08       	mov    ds:0x820d2a0,eax
 805d439:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 805d43e:	8b 15 a8 d2 20 08    	mov    edx,DWORD PTR ds:0x820d2a8
 805d444:	8b 04 85 60 43 06 08 	mov    eax,DWORD PTR [eax*4+0x8064360]
 805d44b:	8b 04 90             	mov    eax,DWORD PTR [eax+edx*4]
 805d44e:	a3 a0 d2 20 08       	mov    ds:0x820d2a0,eax
 805d453:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 805d458:	8b 15 ac d2 20 08    	mov    edx,DWORD PTR ds:0x820d2ac
 805d45e:	8b 04 85 60 43 06 08 	mov    eax,DWORD PTR [eax*4+0x8064360]
 805d465:	8b 04 90             	mov    eax,DWORD PTR [eax+edx*4]
 805d468:	a3 a0 d2 20 08       	mov    ds:0x820d2a0,eax
 805d46d:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 805d472:	a3 a0 d2 20 08       	mov    ds:0x820d2a0,eax
 805d477:	8b 0d a0 d2 20 08    	mov    ecx,DWORD PTR ds:0x820d2a0
 805d47d:	c7 05 34 d4 40 08 00 	mov    DWORD PTR ds:0x840d434,0x8064300
 805d484:	43 06 08 
 805d487:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805d48e:	8b 15 50 d4 60 08    	mov    edx,DWORD PTR ds:0x860d450
 805d494:	89 10                	mov    DWORD PTR [eax],edx
 805d496:	c7 05 34 d4 40 08 04 	mov    DWORD PTR ds:0x840d434,0x8064304
 805d49d:	43 06 08 
 805d4a0:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805d4a7:	8b 15 54 d4 60 08    	mov    edx,DWORD PTR ds:0x860d454
 805d4ad:	89 10                	mov    DWORD PTR [eax],edx
 805d4af:	c7 05 34 d4 40 08 08 	mov    DWORD PTR ds:0x840d434,0x8064308
 805d4b6:	43 06 08 
 805d4b9:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805d4c0:	8b 15 58 d4 60 08    	mov    edx,DWORD PTR ds:0x860d458
 805d4c6:	89 10                	mov    DWORD PTR [eax],edx
 805d4c8:	c7 05 34 d4 40 08 0c 	mov    DWORD PTR ds:0x840d434,0x806430c
 805d4cf:	43 06 08 
 805d4d2:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805d4d9:	8b 15 5c d4 60 08    	mov    edx,DWORD PTR ds:0x860d45c
 805d4df:	89 10                	mov    DWORD PTR [eax],edx
 805d4e1:	c7 05 34 d4 40 08 10 	mov    DWORD PTR ds:0x840d434,0x8064310
 805d4e8:	43 06 08 
 805d4eb:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805d4f2:	8b 15 60 d4 60 08    	mov    edx,DWORD PTR ds:0x860d460
 805d4f8:	89 10                	mov    DWORD PTR [eax],edx
 805d4fa:	c7 05 34 d4 40 08 14 	mov    DWORD PTR ds:0x840d434,0x8064314
 805d501:	43 06 08 
 805d504:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805d50b:	8b 15 64 d4 60 08    	mov    edx,DWORD PTR ds:0x860d464
 805d511:	89 10                	mov    DWORD PTR [eax],edx
 805d513:	c7 05 34 d4 40 08 18 	mov    DWORD PTR ds:0x840d434,0x8064318
 805d51a:	43 06 08 
 805d51d:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805d524:	8b 15 68 d4 60 08    	mov    edx,DWORD PTR ds:0x860d468
 805d52a:	89 10                	mov    DWORD PTR [eax],edx
 805d52c:	c7 05 34 d4 40 08 20 	mov    DWORD PTR ds:0x840d434,0x8064320
 805d533:	43 06 08 
 805d536:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805d53d:	8b 15 6c d4 60 08    	mov    edx,DWORD PTR ds:0x860d46c
 805d543:	89 10                	mov    DWORD PTR [eax],edx
 805d545:	8b 15 70 d4 60 08    	mov    edx,DWORD PTR ds:0x860d470
 805d54b:	89 50 04             	mov    DWORD PTR [eax+0x4],edx
 805d54e:	c7 05 34 d4 40 08 28 	mov    DWORD PTR ds:0x840d434,0x8064328
 805d555:	43 06 08 
 805d558:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805d55f:	8b 15 74 d4 60 08    	mov    edx,DWORD PTR ds:0x860d474
 805d565:	89 10                	mov    DWORD PTR [eax],edx
 805d567:	8b 15 78 d4 60 08    	mov    edx,DWORD PTR ds:0x860d478
 805d56d:	89 50 04             	mov    DWORD PTR [eax+0x4],edx
 805d570:	c7 05 34 d4 40 08 30 	mov    DWORD PTR ds:0x840d434,0x8064330
 805d577:	43 06 08 
 805d57a:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805d581:	8b 15 7c d4 60 08    	mov    edx,DWORD PTR ds:0x860d47c
 805d587:	89 10                	mov    DWORD PTR [eax],edx
 805d589:	8b 15 80 d4 60 08    	mov    edx,DWORD PTR ds:0x860d480
 805d58f:	89 50 04             	mov    DWORD PTR [eax+0x4],edx
 805d592:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 805d597:	8b 04 85 10 d4 40 08 	mov    eax,DWORD PTR [eax*4+0x840d410]
 805d59e:	c7 00 01 00 00 00    	mov    DWORD PTR [eax],0x1
 805d5a4:	a1 f4 d3 40 08       	mov    eax,ds:0x840d3f4
 805d5a9:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805d5af:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805d5b5:	a3 0c 43 06 08       	mov    ds:0x806430c,eax
 805d5ba:	a1 0c 43 06 08       	mov    eax,ds:0x806430c
 805d5bf:	8b 15 18 d4 40 08    	mov    edx,DWORD PTR ds:0x840d418
 805d5c5:	a3 34 d4 40 08       	mov    ds:0x840d434,eax
 805d5ca:	8b 04 95 30 d4 40 08 	mov    eax,DWORD PTR [edx*4+0x840d430]
 805d5d1:	8b 00                	mov    eax,DWORD PTR [eax]
 805d5d3:	a3 0c 43 06 08       	mov    ds:0x806430c,eax
 805d5d8:	a1 f4 d3 40 08       	mov    eax,ds:0x840d3f4
 805d5dd:	ba 77 ff ff ff       	mov    edx,0xffffff77
 805d5e2:	a3 b0 d2 20 08       	mov    ds:0x820d2b0,eax
 805d5e7:	89 15 b4 d2 20 08    	mov    DWORD PTR ds:0x820d2b4,edx
 805d5ed:	b8 00 00 00 00       	mov    eax,0x0
 805d5f2:	b9 00 00 00 00       	mov    ecx,0x0
 805d5f7:	c7 05 c0 d2 20 08 00 	mov    DWORD PTR ds:0x820d2c0,0x0
 805d5fe:	00 00 00 
 805d601:	66 a1 b0 d2 20 08    	mov    ax,ds:0x820d2b0
 805d607:	66 8b 0d b4 d2 20 08 	mov    cx,WORD PTR ds:0x820d2b4
 805d60e:	8b 14 85 f0 81 07 08 	mov    edx,DWORD PTR [eax*4+0x80781f0]
 805d615:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 805d618:	66 8b 0d c2 d2 20 08 	mov    cx,WORD PTR ds:0x820d2c2
 805d61f:	8b 14 95 f0 81 07 08 	mov    edx,DWORD PTR [edx*4+0x80781f0]
 805d626:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 805d629:	66 89 15 b8 d2 20 08 	mov    WORD PTR ds:0x820d2b8,dx
 805d630:	89 15 c0 d2 20 08    	mov    DWORD PTR ds:0x820d2c0,edx
 805d636:	66 a1 b2 d2 20 08    	mov    ax,ds:0x820d2b2
 805d63c:	66 8b 0d b6 d2 20 08 	mov    cx,WORD PTR ds:0x820d2b6
 805d643:	8b 14 85 f0 81 07 08 	mov    edx,DWORD PTR [eax*4+0x80781f0]
 805d64a:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 805d64d:	66 8b 0d c2 d2 20 08 	mov    cx,WORD PTR ds:0x820d2c2
 805d654:	8b 14 95 f0 81 07 08 	mov    edx,DWORD PTR [edx*4+0x80781f0]
 805d65b:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 805d65e:	66 89 15 ba d2 20 08 	mov    WORD PTR ds:0x820d2ba,dx
 805d665:	89 15 c0 d2 20 08    	mov    DWORD PTR ds:0x820d2c0,edx
 805d66b:	a1 b8 d2 20 08       	mov    eax,ds:0x820d2b8
 805d670:	a3 08 43 06 08       	mov    ds:0x8064308,eax
 805d675:	a1 0c 43 06 08       	mov    eax,ds:0x806430c
 805d67a:	8b 15 08 43 06 08    	mov    edx,DWORD PTR ds:0x8064308
 805d680:	a3 b0 d2 20 08       	mov    ds:0x820d2b0,eax
 805d685:	89 15 b4 d2 20 08    	mov    DWORD PTR ds:0x820d2b4,edx
 805d68b:	b8 00 00 00 00       	mov    eax,0x0
 805d690:	b9 00 00 00 00       	mov    ecx,0x0
 805d695:	c7 05 c0 d2 20 08 00 	mov    DWORD PTR ds:0x820d2c0,0x0
 805d69c:	00 00 00 
 805d69f:	66 a1 b0 d2 20 08    	mov    ax,ds:0x820d2b0
 805d6a5:	66 8b 0d b4 d2 20 08 	mov    cx,WORD PTR ds:0x820d2b4
 805d6ac:	8b 14 85 f0 81 07 08 	mov    edx,DWORD PTR [eax*4+0x80781f0]
 805d6b3:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 805d6b6:	66 8b 0d c2 d2 20 08 	mov    cx,WORD PTR ds:0x820d2c2
 805d6bd:	8b 14 95 f0 81 07 08 	mov    edx,DWORD PTR [edx*4+0x80781f0]
 805d6c4:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 805d6c7:	66 89 15 b8 d2 20 08 	mov    WORD PTR ds:0x820d2b8,dx
 805d6ce:	89 15 c0 d2 20 08    	mov    DWORD PTR ds:0x820d2c0,edx
 805d6d4:	66 a1 b2 d2 20 08    	mov    ax,ds:0x820d2b2
 805d6da:	66 8b 0d b6 d2 20 08 	mov    cx,WORD PTR ds:0x820d2b6
 805d6e1:	8b 14 85 f0 81 07 08 	mov    edx,DWORD PTR [eax*4+0x80781f0]
 805d6e8:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 805d6eb:	66 8b 0d c2 d2 20 08 	mov    cx,WORD PTR ds:0x820d2c2
 805d6f2:	8b 14 95 f0 81 07 08 	mov    edx,DWORD PTR [edx*4+0x80781f0]
 805d6f9:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 805d6fc:	66 89 15 ba d2 20 08 	mov    WORD PTR ds:0x820d2ba,dx
 805d703:	89 15 c0 d2 20 08    	mov    DWORD PTR ds:0x820d2c0,edx
 805d709:	a1 b8 d2 20 08       	mov    eax,ds:0x820d2b8
 805d70e:	a3 0c 43 06 08       	mov    ds:0x806430c,eax
 805d713:	c7 05 00 43 06 08 00 	mov    DWORD PTR ds:0x8064300,0x0
 805d71a:	00 00 00 
 805d71d:	a1 0c 43 06 08       	mov    eax,ds:0x806430c
 805d722:	8b 15 18 d4 40 08    	mov    edx,DWORD PTR ds:0x840d418
 805d728:	a3 34 d4 40 08       	mov    ds:0x840d434,eax
 805d72d:	8b 04 95 30 d4 40 08 	mov    eax,DWORD PTR [edx*4+0x840d430]
 805d734:	8a 15 00 43 06 08    	mov    dl,BYTE PTR ds:0x8064300
 805d73a:	88 10                	mov    BYTE PTR [eax],dl
 805d73c:	a1 f4 d3 40 08       	mov    eax,ds:0x840d3f4
 805d741:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805d747:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805d74d:	a3 0c 43 06 08       	mov    ds:0x806430c,eax
 805d752:	a1 0c 43 06 08       	mov    eax,ds:0x806430c
 805d757:	8b 15 18 d4 40 08    	mov    edx,DWORD PTR ds:0x840d418
 805d75d:	a3 34 d4 40 08       	mov    ds:0x840d434,eax
 805d762:	8b 04 95 30 d4 40 08 	mov    eax,DWORD PTR [edx*4+0x840d430]
 805d769:	8b 00                	mov    eax,DWORD PTR [eax]
 805d76b:	a3 0c 43 06 08       	mov    ds:0x806430c,eax
 805d770:	c7 05 08 43 06 08 01 	mov    DWORD PTR ds:0x8064308,0x1
 805d777:	00 00 00 
 805d77a:	a1 0c 43 06 08       	mov    eax,ds:0x806430c
 805d77f:	8b 15 08 43 06 08    	mov    edx,DWORD PTR ds:0x8064308
 805d785:	a3 b0 d2 20 08       	mov    ds:0x820d2b0,eax
 805d78a:	89 15 b4 d2 20 08    	mov    DWORD PTR ds:0x820d2b4,edx
 805d790:	b8 00 00 00 00       	mov    eax,0x0
 805d795:	b9 00 00 00 00       	mov    ecx,0x0
 805d79a:	c7 05 c0 d2 20 08 01 	mov    DWORD PTR ds:0x820d2c0,0x1
 805d7a1:	00 00 00 
 805d7a4:	66 a1 b0 d2 20 08    	mov    ax,ds:0x820d2b0
 805d7aa:	66 8b 0d b4 d2 20 08 	mov    cx,WORD PTR ds:0x820d2b4
 805d7b1:	66 8b 0c 4d 10 83 17 	mov    cx,WORD PTR [ecx*2+0x8178310]
 805d7b8:	08 
 805d7b9:	8b 14 85 f0 81 07 08 	mov    edx,DWORD PTR [eax*4+0x80781f0]
 805d7c0:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 805d7c3:	8b 14 95 f0 81 07 08 	mov    edx,DWORD PTR [edx*4+0x80781f0]
 805d7ca:	8b 0d c0 d2 20 08    	mov    ecx,DWORD PTR ds:0x820d2c0
 805d7d0:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 805d7d3:	66 89 15 b8 d2 20 08 	mov    WORD PTR ds:0x820d2b8,dx
 805d7da:	89 15 be d2 20 08    	mov    DWORD PTR ds:0x820d2be,edx
 805d7e0:	66 a1 b2 d2 20 08    	mov    ax,ds:0x820d2b2
 805d7e6:	66 8b 0d b6 d2 20 08 	mov    cx,WORD PTR ds:0x820d2b6
 805d7ed:	66 8b 0c 4d 10 83 17 	mov    cx,WORD PTR [ecx*2+0x8178310]
 805d7f4:	08 
 805d7f5:	8b 14 85 f0 81 07 08 	mov    edx,DWORD PTR [eax*4+0x80781f0]
 805d7fc:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 805d7ff:	8b 14 95 f0 81 07 08 	mov    edx,DWORD PTR [edx*4+0x80781f0]
 805d806:	8b 0d c0 d2 20 08    	mov    ecx,DWORD PTR ds:0x820d2c0
 805d80c:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 805d80f:	66 89 15 ba d2 20 08 	mov    WORD PTR ds:0x820d2ba,dx
 805d816:	89 15 be d2 20 08    	mov    DWORD PTR ds:0x820d2be,edx
 805d81c:	a1 b8 d2 20 08       	mov    eax,ds:0x820d2b8
 805d821:	a3 0c 43 06 08       	mov    ds:0x806430c,eax
 805d826:	a1 f4 d3 40 08       	mov    eax,ds:0x840d3f4
 805d82b:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805d831:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805d837:	8b 15 18 d4 40 08    	mov    edx,DWORD PTR ds:0x840d418
 805d83d:	a3 34 d4 40 08       	mov    ds:0x840d434,eax
 805d842:	8b 04 95 30 d4 40 08 	mov    eax,DWORD PTR [edx*4+0x840d430]
 805d849:	8b 15 0c 43 06 08    	mov    edx,DWORD PTR ds:0x806430c
 805d84f:	89 10                	mov    DWORD PTR [eax],edx
 805d851:	a1 28 d4 40 08       	mov    eax,ds:0x840d428
 805d856:	ba 51 d8 05 88       	mov    edx,0x8805d851
 805d85b:	a3 b0 d2 20 08       	mov    ds:0x820d2b0,eax
 805d860:	89 15 b4 d2 20 08    	mov    DWORD PTR ds:0x820d2b4,edx
 805d866:	b8 00 00 00 00       	mov    eax,0x0
 805d86b:	b9 00 00 00 00       	mov    ecx,0x0
 805d870:	ba 00 00 00 00       	mov    edx,0x0
 805d875:	a0 b0 d2 20 08       	mov    al,ds:0x820d2b0
 805d87a:	8b 0c 85 c0 78 06 08 	mov    ecx,DWORD PTR [eax*4+0x80678c0]
 805d881:	8a 15 b4 d2 20 08    	mov    dl,BYTE PTR ds:0x820d2b4
 805d887:	8a 14 11             	mov    dl,BYTE PTR [ecx+edx*1]
 805d88a:	89 15 a0 d2 20 08    	mov    DWORD PTR ds:0x820d2a0,edx
 805d890:	a0 b1 d2 20 08       	mov    al,ds:0x820d2b1
 805d895:	8b 0c 85 c0 78 06 08 	mov    ecx,DWORD PTR [eax*4+0x80678c0]
 805d89c:	8a 15 b5 d2 20 08    	mov    dl,BYTE PTR ds:0x820d2b5
 805d8a2:	8a 14 11             	mov    dl,BYTE PTR [ecx+edx*1]
 805d8a5:	89 15 a4 d2 20 08    	mov    DWORD PTR ds:0x820d2a4,edx
 805d8ab:	a0 b2 d2 20 08       	mov    al,ds:0x820d2b2
 805d8b0:	8b 0c 85 c0 78 06 08 	mov    ecx,DWORD PTR [eax*4+0x80678c0]
 805d8b7:	8a 15 b6 d2 20 08    	mov    dl,BYTE PTR ds:0x820d2b6
 805d8bd:	8a 14 11             	mov    dl,BYTE PTR [ecx+edx*1]
 805d8c0:	89 15 a8 d2 20 08    	mov    DWORD PTR ds:0x820d2a8,edx
 805d8c6:	a0 b3 d2 20 08       	mov    al,ds:0x820d2b3
 805d8cb:	8b 0c 85 c0 78 06 08 	mov    ecx,DWORD PTR [eax*4+0x80678c0]
 805d8d2:	8a 15 b7 d2 20 08    	mov    dl,BYTE PTR ds:0x820d2b7
 805d8d8:	8a 14 11             	mov    dl,BYTE PTR [ecx+edx*1]
 805d8db:	89 15 ac d2 20 08    	mov    DWORD PTR ds:0x820d2ac,edx
 805d8e1:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 805d8e6:	8b 15 a4 d2 20 08    	mov    edx,DWORD PTR ds:0x820d2a4
 805d8ec:	8b 04 85 60 43 06 08 	mov    eax,DWORD PTR [eax*4+0x8064360]
 805d8f3:	8b 04 90             	mov    eax,DWORD PTR [eax+edx*4]
 805d8f6:	a3 a0 d2 20 08       	mov    ds:0x820d2a0,eax
 805d8fb:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 805d900:	8b 15 a8 d2 20 08    	mov    edx,DWORD PTR ds:0x820d2a8
 805d906:	8b 04 85 60 43 06 08 	mov    eax,DWORD PTR [eax*4+0x8064360]
 805d90d:	8b 04 90             	mov    eax,DWORD PTR [eax+edx*4]
 805d910:	a3 a0 d2 20 08       	mov    ds:0x820d2a0,eax
 805d915:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 805d91a:	8b 15 ac d2 20 08    	mov    edx,DWORD PTR ds:0x820d2ac
 805d920:	8b 04 85 60 43 06 08 	mov    eax,DWORD PTR [eax*4+0x8064360]
 805d927:	8b 04 90             	mov    eax,DWORD PTR [eax+edx*4]
 805d92a:	a3 a0 d2 20 08       	mov    ds:0x820d2a0,eax
 805d92f:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 805d934:	a3 a0 d2 20 08       	mov    ds:0x820d2a0,eax
 805d939:	8b 0d a0 d2 20 08    	mov    ecx,DWORD PTR ds:0x820d2a0
 805d93f:	c7 05 34 d4 40 08 00 	mov    DWORD PTR ds:0x840d434,0x8064300
 805d946:	43 06 08 
 805d949:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805d950:	8b 15 50 d4 60 08    	mov    edx,DWORD PTR ds:0x860d450
 805d956:	89 10                	mov    DWORD PTR [eax],edx
 805d958:	c7 05 34 d4 40 08 04 	mov    DWORD PTR ds:0x840d434,0x8064304
 805d95f:	43 06 08 
 805d962:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805d969:	8b 15 54 d4 60 08    	mov    edx,DWORD PTR ds:0x860d454
 805d96f:	89 10                	mov    DWORD PTR [eax],edx
 805d971:	c7 05 34 d4 40 08 08 	mov    DWORD PTR ds:0x840d434,0x8064308
 805d978:	43 06 08 
 805d97b:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805d982:	8b 15 58 d4 60 08    	mov    edx,DWORD PTR ds:0x860d458
 805d988:	89 10                	mov    DWORD PTR [eax],edx
 805d98a:	c7 05 34 d4 40 08 0c 	mov    DWORD PTR ds:0x840d434,0x806430c
 805d991:	43 06 08 
 805d994:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805d99b:	8b 15 5c d4 60 08    	mov    edx,DWORD PTR ds:0x860d45c
 805d9a1:	89 10                	mov    DWORD PTR [eax],edx
 805d9a3:	c7 05 34 d4 40 08 10 	mov    DWORD PTR ds:0x840d434,0x8064310
 805d9aa:	43 06 08 
 805d9ad:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805d9b4:	8b 15 60 d4 60 08    	mov    edx,DWORD PTR ds:0x860d460
 805d9ba:	89 10                	mov    DWORD PTR [eax],edx
 805d9bc:	c7 05 34 d4 40 08 14 	mov    DWORD PTR ds:0x840d434,0x8064314
 805d9c3:	43 06 08 
 805d9c6:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805d9cd:	8b 15 64 d4 60 08    	mov    edx,DWORD PTR ds:0x860d464
 805d9d3:	89 10                	mov    DWORD PTR [eax],edx
 805d9d5:	c7 05 34 d4 40 08 18 	mov    DWORD PTR ds:0x840d434,0x8064318
 805d9dc:	43 06 08 
 805d9df:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805d9e6:	8b 15 68 d4 60 08    	mov    edx,DWORD PTR ds:0x860d468
 805d9ec:	89 10                	mov    DWORD PTR [eax],edx
 805d9ee:	c7 05 34 d4 40 08 20 	mov    DWORD PTR ds:0x840d434,0x8064320
 805d9f5:	43 06 08 
 805d9f8:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805d9ff:	8b 15 6c d4 60 08    	mov    edx,DWORD PTR ds:0x860d46c
 805da05:	89 10                	mov    DWORD PTR [eax],edx
 805da07:	8b 15 70 d4 60 08    	mov    edx,DWORD PTR ds:0x860d470
 805da0d:	89 50 04             	mov    DWORD PTR [eax+0x4],edx
 805da10:	c7 05 34 d4 40 08 28 	mov    DWORD PTR ds:0x840d434,0x8064328
 805da17:	43 06 08 
 805da1a:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805da21:	8b 15 74 d4 60 08    	mov    edx,DWORD PTR ds:0x860d474
 805da27:	89 10                	mov    DWORD PTR [eax],edx
 805da29:	8b 15 78 d4 60 08    	mov    edx,DWORD PTR ds:0x860d478
 805da2f:	89 50 04             	mov    DWORD PTR [eax+0x4],edx
 805da32:	c7 05 34 d4 40 08 30 	mov    DWORD PTR ds:0x840d434,0x8064330
 805da39:	43 06 08 
 805da3c:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805da43:	8b 15 7c d4 60 08    	mov    edx,DWORD PTR ds:0x860d47c
 805da49:	89 10                	mov    DWORD PTR [eax],edx
 805da4b:	8b 15 80 d4 60 08    	mov    edx,DWORD PTR ds:0x860d480
 805da51:	89 50 04             	mov    DWORD PTR [eax+0x4],edx
 805da54:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 805da59:	8b 04 85 10 d4 40 08 	mov    eax,DWORD PTR [eax*4+0x840d410]
 805da60:	c7 00 01 00 00 00    	mov    DWORD PTR [eax],0x1
 805da66:	a1 f4 d3 40 08       	mov    eax,ds:0x840d3f4
 805da6b:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805da71:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805da77:	a3 0c 43 06 08       	mov    ds:0x806430c,eax
 805da7c:	a1 0c 43 06 08       	mov    eax,ds:0x806430c
 805da81:	8b 15 18 d4 40 08    	mov    edx,DWORD PTR ds:0x840d418
 805da87:	a3 34 d4 40 08       	mov    ds:0x840d434,eax
 805da8c:	8b 04 95 30 d4 40 08 	mov    eax,DWORD PTR [edx*4+0x840d430]
 805da93:	8b 00                	mov    eax,DWORD PTR [eax]
 805da95:	a3 0c 43 06 08       	mov    ds:0x806430c,eax
 805da9a:	c7 05 08 43 06 08 00 	mov    DWORD PTR ds:0x8064308,0x0
 805daa1:	00 00 00 
 805daa4:	a1 0c 43 06 08       	mov    eax,ds:0x806430c
 805daa9:	8b 15 08 43 06 08    	mov    edx,DWORD PTR ds:0x8064308
 805daaf:	b9 cd e4 05 88       	mov    ecx,0x8805e4cd
 805dab4:	89 0d c0 d3 20 08    	mov    DWORD PTR ds:0x820d3c0,ecx
 805daba:	a3 b0 d2 20 08       	mov    ds:0x820d2b0,eax
 805dabf:	89 15 b4 d2 20 08    	mov    DWORD PTR ds:0x820d2b4,edx
 805dac5:	89 15 50 d3 20 08    	mov    DWORD PTR ds:0x820d350,edx
 805dacb:	b8 00 00 00 00       	mov    eax,0x0
 805dad0:	b9 00 00 00 00       	mov    ecx,0x0
 805dad5:	c7 05 c0 d2 20 08 01 	mov    DWORD PTR ds:0x820d2c0,0x1
 805dadc:	00 00 00 
 805dadf:	66 a1 b0 d2 20 08    	mov    ax,ds:0x820d2b0
 805dae5:	66 8b 0d b4 d2 20 08 	mov    cx,WORD PTR ds:0x820d2b4
 805daec:	66 8b 0c 4d 10 83 17 	mov    cx,WORD PTR [ecx*2+0x8178310]
 805daf3:	08 
 805daf4:	8b 14 85 f0 81 07 08 	mov    edx,DWORD PTR [eax*4+0x80781f0]
 805dafb:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 805dafe:	8b 14 95 f0 81 07 08 	mov    edx,DWORD PTR [edx*4+0x80781f0]
 805db05:	8b 0d c0 d2 20 08    	mov    ecx,DWORD PTR ds:0x820d2c0
 805db0b:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 805db0e:	66 89 15 b8 d2 20 08 	mov    WORD PTR ds:0x820d2b8,dx
 805db15:	89 15 be d2 20 08    	mov    DWORD PTR ds:0x820d2be,edx
 805db1b:	66 a1 b2 d2 20 08    	mov    ax,ds:0x820d2b2
 805db21:	66 8b 0d b6 d2 20 08 	mov    cx,WORD PTR ds:0x820d2b6
 805db28:	66 8b 0c 4d 10 83 17 	mov    cx,WORD PTR [ecx*2+0x8178310]
 805db2f:	08 
 805db30:	8b 14 85 f0 81 07 08 	mov    edx,DWORD PTR [eax*4+0x80781f0]
 805db37:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 805db3a:	8b 14 95 f0 81 07 08 	mov    edx,DWORD PTR [edx*4+0x80781f0]
 805db41:	8b 0d c0 d2 20 08    	mov    ecx,DWORD PTR ds:0x820d2c0
 805db47:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 805db4a:	66 89 15 ba d2 20 08 	mov    WORD PTR ds:0x820d2ba,dx
 805db51:	89 15 be d2 20 08    	mov    DWORD PTR ds:0x820d2be,edx
 805db57:	a1 50 d3 20 08       	mov    eax,ds:0x820d350
 805db5c:	a3 b4 d2 20 08       	mov    ds:0x820d2b4,eax
 805db61:	b8 00 00 00 00       	mov    eax,0x0
 805db66:	a0 c0 d2 20 08       	mov    al,ds:0x820d2c0
 805db6b:	8a 80 d0 45 06 08    	mov    al,BYTE PTR [eax+0x80645d0]
 805db71:	a2 bc d3 20 08       	mov    ds:0x820d3bc,al
 805db76:	a0 bb d2 20 08       	mov    al,ds:0x820d2bb
 805db7b:	8b 04 85 50 64 06 08 	mov    eax,DWORD PTR [eax*4+0x8066450]
 805db82:	a2 b4 d3 20 08       	mov    ds:0x820d3b4,al
 805db87:	b8 00 00 00 00       	mov    eax,0x0
 805db8c:	ba 00 00 00 00       	mov    edx,0x0
 805db91:	8a 15 b8 d2 20 08    	mov    dl,BYTE PTR ds:0x820d2b8
 805db97:	8a 84 02 c0 43 06 08 	mov    al,BYTE PTR [edx+eax*1+0x80643c0]
 805db9e:	8a 15 b9 d2 20 08    	mov    dl,BYTE PTR ds:0x820d2b9
 805dba4:	8a 84 02 c0 43 06 08 	mov    al,BYTE PTR [edx+eax*1+0x80643c0]
 805dbab:	8a 15 ba d2 20 08    	mov    dl,BYTE PTR ds:0x820d2ba
 805dbb1:	8a 84 02 c0 43 06 08 	mov    al,BYTE PTR [edx+eax*1+0x80643c0]
 805dbb8:	8a 15 bb d2 20 08    	mov    dl,BYTE PTR ds:0x820d2bb
 805dbbe:	8a 84 02 c0 43 06 08 	mov    al,BYTE PTR [edx+eax*1+0x80643c0]
 805dbc5:	8a 80 d0 45 06 08    	mov    al,BYTE PTR [eax+0x80645d0]
 805dbcb:	a2 b0 d3 20 08       	mov    ds:0x820d3b0,al
 805dbd0:	ba 40 d2 20 08       	mov    edx,0x820d240
 805dbd5:	a0 b3 d2 20 08       	mov    al,ds:0x820d2b3
 805dbda:	8b 04 85 50 64 06 08 	mov    eax,DWORD PTR [eax*4+0x8066450]
 805dbe1:	8b 14 82             	mov    edx,DWORD PTR [edx+eax*4]
 805dbe4:	a0 b7 d2 20 08       	mov    al,ds:0x820d2b7
 805dbe9:	8b 04 85 50 64 06 08 	mov    eax,DWORD PTR [eax*4+0x8066450]
 805dbf0:	8b 14 82             	mov    edx,DWORD PTR [edx+eax*4]
 805dbf3:	a0 bb d2 20 08       	mov    al,ds:0x820d2bb
 805dbf8:	8b 04 85 50 64 06 08 	mov    eax,DWORD PTR [eax*4+0x8066450]
 805dbff:	8b 14 82             	mov    edx,DWORD PTR [edx+eax*4]
 805dc02:	8b 12                	mov    edx,DWORD PTR [edx]
 805dc04:	88 15 b8 d3 20 08    	mov    BYTE PTR ds:0x820d3b8,dl
 805dc0a:	a1 b4 d3 20 08       	mov    eax,ds:0x820d3b4
 805dc0f:	8b 15 b8 d3 20 08    	mov    edx,DWORD PTR ds:0x820d3b8
 805dc15:	8b 04 85 80 43 06 08 	mov    eax,DWORD PTR [eax*4+0x8064380]
 805dc1c:	8b 04 90             	mov    eax,DWORD PTR [eax+edx*4]
 805dc1f:	a3 a0 d2 20 08       	mov    ds:0x820d2a0,eax
 805dc24:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 805dc29:	8b 15 b0 d3 20 08    	mov    edx,DWORD PTR ds:0x820d3b0
 805dc2f:	8b 04 85 40 43 06 08 	mov    eax,DWORD PTR [eax*4+0x8064340]
 805dc36:	8b 04 90             	mov    eax,DWORD PTR [eax+edx*4]
 805dc39:	a3 a0 d2 20 08       	mov    ds:0x820d2a0,eax
 805dc3e:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 805dc43:	8b 15 18 d4 40 08    	mov    edx,DWORD PTR ds:0x840d418
 805dc49:	8b 04 85 60 43 06 08 	mov    eax,DWORD PTR [eax*4+0x8064360]
 805dc50:	8b 04 90             	mov    eax,DWORD PTR [eax+edx*4]
 805dc53:	a3 a0 d2 20 08       	mov    ds:0x820d2a0,eax
 805dc58:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 805dc5d:	8b 04 85 20 d4 40 08 	mov    eax,DWORD PTR [eax*4+0x840d420]
 805dc64:	8b 15 c0 d3 20 08    	mov    edx,DWORD PTR ds:0x820d3c0
 805dc6a:	89 10                	mov    DWORD PTR [eax],edx
 805dc6c:	8b 0d a0 d2 20 08    	mov    ecx,DWORD PTR ds:0x820d2a0
 805dc72:	c7 05 34 d4 40 08 50 	mov    DWORD PTR ds:0x840d434,0x860d450
 805dc79:	d4 60 08 
 805dc7c:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805dc83:	8b 15 00 43 06 08    	mov    edx,DWORD PTR ds:0x8064300
 805dc89:	89 10                	mov    DWORD PTR [eax],edx
 805dc8b:	8b 15 04 43 06 08    	mov    edx,DWORD PTR ds:0x8064304
 805dc91:	89 50 04             	mov    DWORD PTR [eax+0x4],edx
 805dc94:	8b 15 08 43 06 08    	mov    edx,DWORD PTR ds:0x8064308
 805dc9a:	89 50 08             	mov    DWORD PTR [eax+0x8],edx
 805dc9d:	8b 15 0c 43 06 08    	mov    edx,DWORD PTR ds:0x806430c
 805dca3:	89 50 0c             	mov    DWORD PTR [eax+0xc],edx
 805dca6:	c7 05 34 d4 40 08 60 	mov    DWORD PTR ds:0x840d434,0x860d460
 805dcad:	d4 60 08 
 805dcb0:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805dcb7:	8b 15 10 43 06 08    	mov    edx,DWORD PTR ds:0x8064310
 805dcbd:	89 10                	mov    DWORD PTR [eax],edx
 805dcbf:	8b 15 14 43 06 08    	mov    edx,DWORD PTR ds:0x8064314
 805dcc5:	89 50 04             	mov    DWORD PTR [eax+0x4],edx
 805dcc8:	8b 15 18 43 06 08    	mov    edx,DWORD PTR ds:0x8064318
 805dcce:	89 50 08             	mov    DWORD PTR [eax+0x8],edx
 805dcd1:	c7 05 34 d4 40 08 6c 	mov    DWORD PTR ds:0x840d434,0x860d46c
 805dcd8:	d4 60 08 
 805dcdb:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805dce2:	8b 15 20 43 06 08    	mov    edx,DWORD PTR ds:0x8064320
 805dce8:	89 10                	mov    DWORD PTR [eax],edx
 805dcea:	8b 15 24 43 06 08    	mov    edx,DWORD PTR ds:0x8064324
 805dcf0:	89 50 04             	mov    DWORD PTR [eax+0x4],edx
 805dcf3:	8b 15 28 43 06 08    	mov    edx,DWORD PTR ds:0x8064328
 805dcf9:	89 50 08             	mov    DWORD PTR [eax+0x8],edx
 805dcfc:	8b 15 2c 43 06 08    	mov    edx,DWORD PTR ds:0x806432c
 805dd02:	89 50 0c             	mov    DWORD PTR [eax+0xc],edx
 805dd05:	8b 15 30 43 06 08    	mov    edx,DWORD PTR ds:0x8064330
 805dd0b:	89 50 10             	mov    DWORD PTR [eax+0x10],edx
 805dd0e:	8b 15 34 43 06 08    	mov    edx,DWORD PTR ds:0x8064334
 805dd14:	89 50 14             	mov    DWORD PTR [eax+0x14],edx
 805dd17:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 805dd1c:	8b 04 85 10 d4 40 08 	mov    eax,DWORD PTR [eax*4+0x840d410]
 805dd23:	c7 00 00 00 00 00    	mov    DWORD PTR [eax],0x0
 805dd29:	a1 f4 d3 40 08       	mov    eax,ds:0x840d3f4
 805dd2e:	ba 77 ff ff ff       	mov    edx,0xffffff77
 805dd33:	a3 b0 d2 20 08       	mov    ds:0x820d2b0,eax
 805dd38:	89 15 b4 d2 20 08    	mov    DWORD PTR ds:0x820d2b4,edx
 805dd3e:	b8 00 00 00 00       	mov    eax,0x0
 805dd43:	b9 00 00 00 00       	mov    ecx,0x0
 805dd48:	c7 05 c0 d2 20 08 00 	mov    DWORD PTR ds:0x820d2c0,0x0
 805dd4f:	00 00 00 
 805dd52:	66 a1 b0 d2 20 08    	mov    ax,ds:0x820d2b0
 805dd58:	66 8b 0d b4 d2 20 08 	mov    cx,WORD PTR ds:0x820d2b4
 805dd5f:	8b 14 85 f0 81 07 08 	mov    edx,DWORD PTR [eax*4+0x80781f0]
 805dd66:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 805dd69:	66 8b 0d c2 d2 20 08 	mov    cx,WORD PTR ds:0x820d2c2
 805dd70:	8b 14 95 f0 81 07 08 	mov    edx,DWORD PTR [edx*4+0x80781f0]
 805dd77:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 805dd7a:	66 89 15 b8 d2 20 08 	mov    WORD PTR ds:0x820d2b8,dx
 805dd81:	89 15 c0 d2 20 08    	mov    DWORD PTR ds:0x820d2c0,edx
 805dd87:	66 a1 b2 d2 20 08    	mov    ax,ds:0x820d2b2
 805dd8d:	66 8b 0d b6 d2 20 08 	mov    cx,WORD PTR ds:0x820d2b6
 805dd94:	8b 14 85 f0 81 07 08 	mov    edx,DWORD PTR [eax*4+0x80781f0]
 805dd9b:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 805dd9e:	66 8b 0d c2 d2 20 08 	mov    cx,WORD PTR ds:0x820d2c2
 805dda5:	8b 14 95 f0 81 07 08 	mov    edx,DWORD PTR [edx*4+0x80781f0]
 805ddac:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 805ddaf:	66 89 15 ba d2 20 08 	mov    WORD PTR ds:0x820d2ba,dx
 805ddb6:	89 15 c0 d2 20 08    	mov    DWORD PTR ds:0x820d2c0,edx
 805ddbc:	a1 b8 d2 20 08       	mov    eax,ds:0x820d2b8
 805ddc1:	a3 08 43 06 08       	mov    ds:0x8064308,eax
 805ddc6:	a1 0c 43 06 08       	mov    eax,ds:0x806430c
 805ddcb:	8b 15 08 43 06 08    	mov    edx,DWORD PTR ds:0x8064308
 805ddd1:	a3 b0 d2 20 08       	mov    ds:0x820d2b0,eax
 805ddd6:	89 15 b4 d2 20 08    	mov    DWORD PTR ds:0x820d2b4,edx
 805dddc:	b8 00 00 00 00       	mov    eax,0x0
 805dde1:	b9 00 00 00 00       	mov    ecx,0x0
 805dde6:	c7 05 c0 d2 20 08 00 	mov    DWORD PTR ds:0x820d2c0,0x0
 805dded:	00 00 00 
 805ddf0:	66 a1 b0 d2 20 08    	mov    ax,ds:0x820d2b0
 805ddf6:	66 8b 0d b4 d2 20 08 	mov    cx,WORD PTR ds:0x820d2b4
 805ddfd:	8b 14 85 f0 81 07 08 	mov    edx,DWORD PTR [eax*4+0x80781f0]
 805de04:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 805de07:	66 8b 0d c2 d2 20 08 	mov    cx,WORD PTR ds:0x820d2c2
 805de0e:	8b 14 95 f0 81 07 08 	mov    edx,DWORD PTR [edx*4+0x80781f0]
 805de15:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 805de18:	66 89 15 b8 d2 20 08 	mov    WORD PTR ds:0x820d2b8,dx
 805de1f:	89 15 c0 d2 20 08    	mov    DWORD PTR ds:0x820d2c0,edx
 805de25:	66 a1 b2 d2 20 08    	mov    ax,ds:0x820d2b2
 805de2b:	66 8b 0d b6 d2 20 08 	mov    cx,WORD PTR ds:0x820d2b6
 805de32:	8b 14 85 f0 81 07 08 	mov    edx,DWORD PTR [eax*4+0x80781f0]
 805de39:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 805de3c:	66 8b 0d c2 d2 20 08 	mov    cx,WORD PTR ds:0x820d2c2
 805de43:	8b 14 95 f0 81 07 08 	mov    edx,DWORD PTR [edx*4+0x80781f0]
 805de4a:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 805de4d:	66 89 15 ba d2 20 08 	mov    WORD PTR ds:0x820d2ba,dx
 805de54:	89 15 c0 d2 20 08    	mov    DWORD PTR ds:0x820d2c0,edx
 805de5a:	a1 b8 d2 20 08       	mov    eax,ds:0x820d2b8
 805de5f:	a3 08 43 06 08       	mov    ds:0x8064308,eax
 805de64:	a1 08 43 06 08       	mov    eax,ds:0x8064308
 805de69:	8b 15 18 d4 40 08    	mov    edx,DWORD PTR ds:0x840d418
 805de6f:	a3 34 d4 40 08       	mov    ds:0x840d434,eax
 805de74:	8b 04 95 30 d4 40 08 	mov    eax,DWORD PTR [edx*4+0x840d430]
 805de7b:	ba 00 00 00 00       	mov    edx,0x0
 805de80:	8a 10                	mov    dl,BYTE PTR [eax]
 805de82:	89 15 00 43 06 08    	mov    DWORD PTR ds:0x8064300,edx
 805de88:	ba 00 00 00 00       	mov    edx,0x0
 805de8d:	8a 15 00 43 06 08    	mov    dl,BYTE PTR ds:0x8064300
 805de93:	8b 14 95 30 ce 20 08 	mov    edx,DWORD PTR [edx*4+0x820ce30]
 805de9a:	89 15 08 43 06 08    	mov    DWORD PTR ds:0x8064308,edx
 805dea0:	c7 05 04 43 06 08 0a 	mov    DWORD PTR ds:0x8064304,0xa
 805dea7:	00 00 00 
 805deaa:	a1 08 43 06 08       	mov    eax,ds:0x8064308
 805deaf:	8b 15 04 43 06 08    	mov    edx,DWORD PTR ds:0x8064304
 805deb5:	b9 8f d3 05 88       	mov    ecx,0x8805d38f
 805deba:	89 0d c0 d3 20 08    	mov    DWORD PTR ds:0x820d3c0,ecx
 805dec0:	a3 b0 d2 20 08       	mov    ds:0x820d2b0,eax
 805dec5:	89 15 b4 d2 20 08    	mov    DWORD PTR ds:0x820d2b4,edx
 805decb:	89 15 50 d3 20 08    	mov    DWORD PTR ds:0x820d350,edx
 805ded1:	b8 00 00 00 00       	mov    eax,0x0
 805ded6:	b9 00 00 00 00       	mov    ecx,0x0
 805dedb:	c7 05 c0 d2 20 08 01 	mov    DWORD PTR ds:0x820d2c0,0x1
 805dee2:	00 00 00 
 805dee5:	66 a1 b0 d2 20 08    	mov    ax,ds:0x820d2b0
 805deeb:	66 8b 0d b4 d2 20 08 	mov    cx,WORD PTR ds:0x820d2b4
 805def2:	66 8b 0c 4d 10 83 17 	mov    cx,WORD PTR [ecx*2+0x8178310]
 805def9:	08 
 805defa:	8b 14 85 f0 81 07 08 	mov    edx,DWORD PTR [eax*4+0x80781f0]
 805df01:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 805df04:	8b 14 95 f0 81 07 08 	mov    edx,DWORD PTR [edx*4+0x80781f0]
 805df0b:	8b 0d c0 d2 20 08    	mov    ecx,DWORD PTR ds:0x820d2c0
 805df11:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 805df14:	66 89 15 b8 d2 20 08 	mov    WORD PTR ds:0x820d2b8,dx
 805df1b:	89 15 be d2 20 08    	mov    DWORD PTR ds:0x820d2be,edx
 805df21:	66 a1 b2 d2 20 08    	mov    ax,ds:0x820d2b2
 805df27:	66 8b 0d b6 d2 20 08 	mov    cx,WORD PTR ds:0x820d2b6
 805df2e:	66 8b 0c 4d 10 83 17 	mov    cx,WORD PTR [ecx*2+0x8178310]
 805df35:	08 
 805df36:	8b 14 85 f0 81 07 08 	mov    edx,DWORD PTR [eax*4+0x80781f0]
 805df3d:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 805df40:	8b 14 95 f0 81 07 08 	mov    edx,DWORD PTR [edx*4+0x80781f0]
 805df47:	8b 0d c0 d2 20 08    	mov    ecx,DWORD PTR ds:0x820d2c0
 805df4d:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 805df50:	66 89 15 ba d2 20 08 	mov    WORD PTR ds:0x820d2ba,dx
 805df57:	89 15 be d2 20 08    	mov    DWORD PTR ds:0x820d2be,edx
 805df5d:	a1 50 d3 20 08       	mov    eax,ds:0x820d350
 805df62:	a3 b4 d2 20 08       	mov    ds:0x820d2b4,eax
 805df67:	b8 00 00 00 00       	mov    eax,0x0
 805df6c:	a0 c0 d2 20 08       	mov    al,ds:0x820d2c0
 805df71:	8a 80 d0 45 06 08    	mov    al,BYTE PTR [eax+0x80645d0]
 805df77:	a2 bc d3 20 08       	mov    ds:0x820d3bc,al
 805df7c:	a0 bb d2 20 08       	mov    al,ds:0x820d2bb
 805df81:	8b 04 85 50 64 06 08 	mov    eax,DWORD PTR [eax*4+0x8066450]
 805df88:	a2 b4 d3 20 08       	mov    ds:0x820d3b4,al
 805df8d:	b8 00 00 00 00       	mov    eax,0x0
 805df92:	ba 00 00 00 00       	mov    edx,0x0
 805df97:	8a 15 b8 d2 20 08    	mov    dl,BYTE PTR ds:0x820d2b8
 805df9d:	8a 84 02 c0 43 06 08 	mov    al,BYTE PTR [edx+eax*1+0x80643c0]
 805dfa4:	8a 15 b9 d2 20 08    	mov    dl,BYTE PTR ds:0x820d2b9
 805dfaa:	8a 84 02 c0 43 06 08 	mov    al,BYTE PTR [edx+eax*1+0x80643c0]
 805dfb1:	8a 15 ba d2 20 08    	mov    dl,BYTE PTR ds:0x820d2ba
 805dfb7:	8a 84 02 c0 43 06 08 	mov    al,BYTE PTR [edx+eax*1+0x80643c0]
 805dfbe:	8a 15 bb d2 20 08    	mov    dl,BYTE PTR ds:0x820d2bb
 805dfc4:	8a 84 02 c0 43 06 08 	mov    al,BYTE PTR [edx+eax*1+0x80643c0]
 805dfcb:	8a 80 d0 45 06 08    	mov    al,BYTE PTR [eax+0x80645d0]
 805dfd1:	a2 b0 d3 20 08       	mov    ds:0x820d3b0,al
 805dfd6:	ba 40 d2 20 08       	mov    edx,0x820d240
 805dfdb:	a0 b3 d2 20 08       	mov    al,ds:0x820d2b3
 805dfe0:	8b 04 85 50 64 06 08 	mov    eax,DWORD PTR [eax*4+0x8066450]
 805dfe7:	8b 14 82             	mov    edx,DWORD PTR [edx+eax*4]
 805dfea:	a0 b7 d2 20 08       	mov    al,ds:0x820d2b7
 805dfef:	8b 04 85 50 64 06 08 	mov    eax,DWORD PTR [eax*4+0x8066450]
 805dff6:	8b 14 82             	mov    edx,DWORD PTR [edx+eax*4]
 805dff9:	a0 bb d2 20 08       	mov    al,ds:0x820d2bb
 805dffe:	8b 04 85 50 64 06 08 	mov    eax,DWORD PTR [eax*4+0x8066450]
 805e005:	8b 14 82             	mov    edx,DWORD PTR [edx+eax*4]
 805e008:	8b 12                	mov    edx,DWORD PTR [edx]
 805e00a:	88 15 b8 d3 20 08    	mov    BYTE PTR ds:0x820d3b8,dl
 805e010:	a1 b0 d3 20 08       	mov    eax,ds:0x820d3b0
 805e015:	8b 15 18 d4 40 08    	mov    edx,DWORD PTR ds:0x840d418
 805e01b:	8b 04 85 60 43 06 08 	mov    eax,DWORD PTR [eax*4+0x8064360]
 805e022:	8b 04 90             	mov    eax,DWORD PTR [eax+edx*4]
 805e025:	a3 a0 d2 20 08       	mov    ds:0x820d2a0,eax
 805e02a:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 805e02f:	8b 04 85 20 d4 40 08 	mov    eax,DWORD PTR [eax*4+0x840d420]
 805e036:	8b 15 c0 d3 20 08    	mov    edx,DWORD PTR ds:0x820d3c0
 805e03c:	89 10                	mov    DWORD PTR [eax],edx
 805e03e:	8b 0d a0 d2 20 08    	mov    ecx,DWORD PTR ds:0x820d2a0
 805e044:	c7 05 34 d4 40 08 50 	mov    DWORD PTR ds:0x840d434,0x860d450
 805e04b:	d4 60 08 
 805e04e:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805e055:	8b 15 00 43 06 08    	mov    edx,DWORD PTR ds:0x8064300
 805e05b:	89 10                	mov    DWORD PTR [eax],edx
 805e05d:	8b 15 04 43 06 08    	mov    edx,DWORD PTR ds:0x8064304
 805e063:	89 50 04             	mov    DWORD PTR [eax+0x4],edx
 805e066:	8b 15 08 43 06 08    	mov    edx,DWORD PTR ds:0x8064308
 805e06c:	89 50 08             	mov    DWORD PTR [eax+0x8],edx
 805e06f:	8b 15 0c 43 06 08    	mov    edx,DWORD PTR ds:0x806430c
 805e075:	89 50 0c             	mov    DWORD PTR [eax+0xc],edx
 805e078:	c7 05 34 d4 40 08 60 	mov    DWORD PTR ds:0x840d434,0x860d460
 805e07f:	d4 60 08 
 805e082:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805e089:	8b 15 10 43 06 08    	mov    edx,DWORD PTR ds:0x8064310
 805e08f:	89 10                	mov    DWORD PTR [eax],edx
 805e091:	8b 15 14 43 06 08    	mov    edx,DWORD PTR ds:0x8064314
 805e097:	89 50 04             	mov    DWORD PTR [eax+0x4],edx
 805e09a:	8b 15 18 43 06 08    	mov    edx,DWORD PTR ds:0x8064318
 805e0a0:	89 50 08             	mov    DWORD PTR [eax+0x8],edx
 805e0a3:	c7 05 34 d4 40 08 6c 	mov    DWORD PTR ds:0x840d434,0x860d46c
 805e0aa:	d4 60 08 
 805e0ad:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805e0b4:	8b 15 20 43 06 08    	mov    edx,DWORD PTR ds:0x8064320
 805e0ba:	89 10                	mov    DWORD PTR [eax],edx
 805e0bc:	8b 15 24 43 06 08    	mov    edx,DWORD PTR ds:0x8064324
 805e0c2:	89 50 04             	mov    DWORD PTR [eax+0x4],edx
 805e0c5:	8b 15 28 43 06 08    	mov    edx,DWORD PTR ds:0x8064328
 805e0cb:	89 50 08             	mov    DWORD PTR [eax+0x8],edx
 805e0ce:	8b 15 2c 43 06 08    	mov    edx,DWORD PTR ds:0x806432c
 805e0d4:	89 50 0c             	mov    DWORD PTR [eax+0xc],edx
 805e0d7:	8b 15 30 43 06 08    	mov    edx,DWORD PTR ds:0x8064330
 805e0dd:	89 50 10             	mov    DWORD PTR [eax+0x10],edx
 805e0e0:	8b 15 34 43 06 08    	mov    edx,DWORD PTR ds:0x8064334
 805e0e6:	89 50 14             	mov    DWORD PTR [eax+0x14],edx
 805e0e9:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 805e0ee:	8b 04 85 10 d4 40 08 	mov    eax,DWORD PTR [eax*4+0x840d410]
 805e0f5:	c7 00 00 00 00 00    	mov    DWORD PTR [eax],0x0
 805e0fb:	a1 f4 d3 40 08       	mov    eax,ds:0x840d3f4
 805e100:	ba 77 ff ff ff       	mov    edx,0xffffff77
 805e105:	a3 b0 d2 20 08       	mov    ds:0x820d2b0,eax
 805e10a:	89 15 b4 d2 20 08    	mov    DWORD PTR ds:0x820d2b4,edx
 805e110:	b8 00 00 00 00       	mov    eax,0x0
 805e115:	b9 00 00 00 00       	mov    ecx,0x0
 805e11a:	c7 05 c0 d2 20 08 00 	mov    DWORD PTR ds:0x820d2c0,0x0
 805e121:	00 00 00 
 805e124:	66 a1 b0 d2 20 08    	mov    ax,ds:0x820d2b0
 805e12a:	66 8b 0d b4 d2 20 08 	mov    cx,WORD PTR ds:0x820d2b4
 805e131:	8b 14 85 f0 81 07 08 	mov    edx,DWORD PTR [eax*4+0x80781f0]
 805e138:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 805e13b:	66 8b 0d c2 d2 20 08 	mov    cx,WORD PTR ds:0x820d2c2
 805e142:	8b 14 95 f0 81 07 08 	mov    edx,DWORD PTR [edx*4+0x80781f0]
 805e149:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 805e14c:	66 89 15 b8 d2 20 08 	mov    WORD PTR ds:0x820d2b8,dx
 805e153:	89 15 c0 d2 20 08    	mov    DWORD PTR ds:0x820d2c0,edx
 805e159:	66 a1 b2 d2 20 08    	mov    ax,ds:0x820d2b2
 805e15f:	66 8b 0d b6 d2 20 08 	mov    cx,WORD PTR ds:0x820d2b6
 805e166:	8b 14 85 f0 81 07 08 	mov    edx,DWORD PTR [eax*4+0x80781f0]
 805e16d:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 805e170:	66 8b 0d c2 d2 20 08 	mov    cx,WORD PTR ds:0x820d2c2
 805e177:	8b 14 95 f0 81 07 08 	mov    edx,DWORD PTR [edx*4+0x80781f0]
 805e17e:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 805e181:	66 89 15 ba d2 20 08 	mov    WORD PTR ds:0x820d2ba,dx
 805e188:	89 15 c0 d2 20 08    	mov    DWORD PTR ds:0x820d2c0,edx
 805e18e:	a1 b8 d2 20 08       	mov    eax,ds:0x820d2b8
 805e193:	a3 08 43 06 08       	mov    ds:0x8064308,eax
 805e198:	a1 0c 43 06 08       	mov    eax,ds:0x806430c
 805e19d:	8b 15 08 43 06 08    	mov    edx,DWORD PTR ds:0x8064308
 805e1a3:	a3 b0 d2 20 08       	mov    ds:0x820d2b0,eax
 805e1a8:	89 15 b4 d2 20 08    	mov    DWORD PTR ds:0x820d2b4,edx
 805e1ae:	b8 00 00 00 00       	mov    eax,0x0
 805e1b3:	b9 00 00 00 00       	mov    ecx,0x0
 805e1b8:	c7 05 c0 d2 20 08 00 	mov    DWORD PTR ds:0x820d2c0,0x0
 805e1bf:	00 00 00 
 805e1c2:	66 a1 b0 d2 20 08    	mov    ax,ds:0x820d2b0
 805e1c8:	66 8b 0d b4 d2 20 08 	mov    cx,WORD PTR ds:0x820d2b4
 805e1cf:	8b 14 85 f0 81 07 08 	mov    edx,DWORD PTR [eax*4+0x80781f0]
 805e1d6:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 805e1d9:	66 8b 0d c2 d2 20 08 	mov    cx,WORD PTR ds:0x820d2c2
 805e1e0:	8b 14 95 f0 81 07 08 	mov    edx,DWORD PTR [edx*4+0x80781f0]
 805e1e7:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 805e1ea:	66 89 15 b8 d2 20 08 	mov    WORD PTR ds:0x820d2b8,dx
 805e1f1:	89 15 c0 d2 20 08    	mov    DWORD PTR ds:0x820d2c0,edx
 805e1f7:	66 a1 b2 d2 20 08    	mov    ax,ds:0x820d2b2
 805e1fd:	66 8b 0d b6 d2 20 08 	mov    cx,WORD PTR ds:0x820d2b6
 805e204:	8b 14 85 f0 81 07 08 	mov    edx,DWORD PTR [eax*4+0x80781f0]
 805e20b:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 805e20e:	66 8b 0d c2 d2 20 08 	mov    cx,WORD PTR ds:0x820d2c2
 805e215:	8b 14 95 f0 81 07 08 	mov    edx,DWORD PTR [edx*4+0x80781f0]
 805e21c:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 805e21f:	66 89 15 ba d2 20 08 	mov    WORD PTR ds:0x820d2ba,dx
 805e226:	89 15 c0 d2 20 08    	mov    DWORD PTR ds:0x820d2c0,edx
 805e22c:	a1 b8 d2 20 08       	mov    eax,ds:0x820d2b8
 805e231:	a3 0c 43 06 08       	mov    ds:0x806430c,eax
 805e236:	a1 0c 43 06 08       	mov    eax,ds:0x806430c
 805e23b:	8b 15 18 d4 40 08    	mov    edx,DWORD PTR ds:0x840d418
 805e241:	a3 34 d4 40 08       	mov    ds:0x840d434,eax
 805e246:	8b 04 95 30 d4 40 08 	mov    eax,DWORD PTR [edx*4+0x840d430]
 805e24d:	ba 00 00 00 00       	mov    edx,0x0
 805e252:	8a 10                	mov    dl,BYTE PTR [eax]
 805e254:	89 15 00 43 06 08    	mov    DWORD PTR ds:0x8064300,edx
 805e25a:	ba 00 00 00 00       	mov    edx,0x0
 805e25f:	8a 15 00 43 06 08    	mov    dl,BYTE PTR ds:0x8064300
 805e265:	8b 14 95 30 ce 20 08 	mov    edx,DWORD PTR [edx*4+0x820ce30]
 805e26c:	89 15 0c 43 06 08    	mov    DWORD PTR ds:0x806430c,edx
 805e272:	c7 05 08 43 06 08 0d 	mov    DWORD PTR ds:0x8064308,0xd
 805e279:	00 00 00 
 805e27c:	a1 0c 43 06 08       	mov    eax,ds:0x806430c
 805e281:	8b 15 08 43 06 08    	mov    edx,DWORD PTR ds:0x8064308
 805e287:	b9 8f d3 05 88       	mov    ecx,0x8805d38f
 805e28c:	89 0d c0 d3 20 08    	mov    DWORD PTR ds:0x820d3c0,ecx
 805e292:	a3 b0 d2 20 08       	mov    ds:0x820d2b0,eax
 805e297:	89 15 b4 d2 20 08    	mov    DWORD PTR ds:0x820d2b4,edx
 805e29d:	89 15 50 d3 20 08    	mov    DWORD PTR ds:0x820d350,edx
 805e2a3:	b8 00 00 00 00       	mov    eax,0x0
 805e2a8:	b9 00 00 00 00       	mov    ecx,0x0
 805e2ad:	c7 05 c0 d2 20 08 01 	mov    DWORD PTR ds:0x820d2c0,0x1
 805e2b4:	00 00 00 
 805e2b7:	66 a1 b0 d2 20 08    	mov    ax,ds:0x820d2b0
 805e2bd:	66 8b 0d b4 d2 20 08 	mov    cx,WORD PTR ds:0x820d2b4
 805e2c4:	66 8b 0c 4d 10 83 17 	mov    cx,WORD PTR [ecx*2+0x8178310]
 805e2cb:	08 
 805e2cc:	8b 14 85 f0 81 07 08 	mov    edx,DWORD PTR [eax*4+0x80781f0]
 805e2d3:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 805e2d6:	8b 14 95 f0 81 07 08 	mov    edx,DWORD PTR [edx*4+0x80781f0]
 805e2dd:	8b 0d c0 d2 20 08    	mov    ecx,DWORD PTR ds:0x820d2c0
 805e2e3:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 805e2e6:	66 89 15 b8 d2 20 08 	mov    WORD PTR ds:0x820d2b8,dx
 805e2ed:	89 15 be d2 20 08    	mov    DWORD PTR ds:0x820d2be,edx
 805e2f3:	66 a1 b2 d2 20 08    	mov    ax,ds:0x820d2b2
 805e2f9:	66 8b 0d b6 d2 20 08 	mov    cx,WORD PTR ds:0x820d2b6
 805e300:	66 8b 0c 4d 10 83 17 	mov    cx,WORD PTR [ecx*2+0x8178310]
 805e307:	08 
 805e308:	8b 14 85 f0 81 07 08 	mov    edx,DWORD PTR [eax*4+0x80781f0]
 805e30f:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 805e312:	8b 14 95 f0 81 07 08 	mov    edx,DWORD PTR [edx*4+0x80781f0]
 805e319:	8b 0d c0 d2 20 08    	mov    ecx,DWORD PTR ds:0x820d2c0
 805e31f:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 805e322:	66 89 15 ba d2 20 08 	mov    WORD PTR ds:0x820d2ba,dx
 805e329:	89 15 be d2 20 08    	mov    DWORD PTR ds:0x820d2be,edx
 805e32f:	a1 50 d3 20 08       	mov    eax,ds:0x820d350
 805e334:	a3 b4 d2 20 08       	mov    ds:0x820d2b4,eax
 805e339:	b8 00 00 00 00       	mov    eax,0x0
 805e33e:	a0 c0 d2 20 08       	mov    al,ds:0x820d2c0
 805e343:	8a 80 d0 45 06 08    	mov    al,BYTE PTR [eax+0x80645d0]
 805e349:	a2 bc d3 20 08       	mov    ds:0x820d3bc,al
 805e34e:	a0 bb d2 20 08       	mov    al,ds:0x820d2bb
 805e353:	8b 04 85 50 64 06 08 	mov    eax,DWORD PTR [eax*4+0x8066450]
 805e35a:	a2 b4 d3 20 08       	mov    ds:0x820d3b4,al
 805e35f:	b8 00 00 00 00       	mov    eax,0x0
 805e364:	ba 00 00 00 00       	mov    edx,0x0
 805e369:	8a 15 b8 d2 20 08    	mov    dl,BYTE PTR ds:0x820d2b8
 805e36f:	8a 84 02 c0 43 06 08 	mov    al,BYTE PTR [edx+eax*1+0x80643c0]
 805e376:	8a 15 b9 d2 20 08    	mov    dl,BYTE PTR ds:0x820d2b9
 805e37c:	8a 84 02 c0 43 06 08 	mov    al,BYTE PTR [edx+eax*1+0x80643c0]
 805e383:	8a 15 ba d2 20 08    	mov    dl,BYTE PTR ds:0x820d2ba
 805e389:	8a 84 02 c0 43 06 08 	mov    al,BYTE PTR [edx+eax*1+0x80643c0]
 805e390:	8a 15 bb d2 20 08    	mov    dl,BYTE PTR ds:0x820d2bb
 805e396:	8a 84 02 c0 43 06 08 	mov    al,BYTE PTR [edx+eax*1+0x80643c0]
 805e39d:	8a 80 d0 45 06 08    	mov    al,BYTE PTR [eax+0x80645d0]
 805e3a3:	a2 b0 d3 20 08       	mov    ds:0x820d3b0,al
 805e3a8:	ba 40 d2 20 08       	mov    edx,0x820d240
 805e3ad:	a0 b3 d2 20 08       	mov    al,ds:0x820d2b3
 805e3b2:	8b 04 85 50 64 06 08 	mov    eax,DWORD PTR [eax*4+0x8066450]
 805e3b9:	8b 14 82             	mov    edx,DWORD PTR [edx+eax*4]
 805e3bc:	a0 b7 d2 20 08       	mov    al,ds:0x820d2b7
 805e3c1:	8b 04 85 50 64 06 08 	mov    eax,DWORD PTR [eax*4+0x8066450]
 805e3c8:	8b 14 82             	mov    edx,DWORD PTR [edx+eax*4]
 805e3cb:	a0 bb d2 20 08       	mov    al,ds:0x820d2bb
 805e3d0:	8b 04 85 50 64 06 08 	mov    eax,DWORD PTR [eax*4+0x8066450]
 805e3d7:	8b 14 82             	mov    edx,DWORD PTR [edx+eax*4]
 805e3da:	8b 12                	mov    edx,DWORD PTR [edx]
 805e3dc:	88 15 b8 d3 20 08    	mov    BYTE PTR ds:0x820d3b8,dl
 805e3e2:	a1 b0 d3 20 08       	mov    eax,ds:0x820d3b0
 805e3e7:	8b 15 18 d4 40 08    	mov    edx,DWORD PTR ds:0x840d418
 805e3ed:	8b 04 85 60 43 06 08 	mov    eax,DWORD PTR [eax*4+0x8064360]
 805e3f4:	8b 04 90             	mov    eax,DWORD PTR [eax+edx*4]
 805e3f7:	a3 a0 d2 20 08       	mov    ds:0x820d2a0,eax
 805e3fc:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 805e401:	8b 04 85 20 d4 40 08 	mov    eax,DWORD PTR [eax*4+0x840d420]
 805e408:	8b 15 c0 d3 20 08    	mov    edx,DWORD PTR ds:0x820d3c0
 805e40e:	89 10                	mov    DWORD PTR [eax],edx
 805e410:	8b 0d a0 d2 20 08    	mov    ecx,DWORD PTR ds:0x820d2a0
 805e416:	c7 05 34 d4 40 08 50 	mov    DWORD PTR ds:0x840d434,0x860d450
 805e41d:	d4 60 08 
 805e420:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805e427:	8b 15 00 43 06 08    	mov    edx,DWORD PTR ds:0x8064300
 805e42d:	89 10                	mov    DWORD PTR [eax],edx
 805e42f:	8b 15 04 43 06 08    	mov    edx,DWORD PTR ds:0x8064304
 805e435:	89 50 04             	mov    DWORD PTR [eax+0x4],edx
 805e438:	8b 15 08 43 06 08    	mov    edx,DWORD PTR ds:0x8064308
 805e43e:	89 50 08             	mov    DWORD PTR [eax+0x8],edx
 805e441:	8b 15 0c 43 06 08    	mov    edx,DWORD PTR ds:0x806430c
 805e447:	89 50 0c             	mov    DWORD PTR [eax+0xc],edx
 805e44a:	c7 05 34 d4 40 08 60 	mov    DWORD PTR ds:0x840d434,0x860d460
 805e451:	d4 60 08 
 805e454:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805e45b:	8b 15 10 43 06 08    	mov    edx,DWORD PTR ds:0x8064310
 805e461:	89 10                	mov    DWORD PTR [eax],edx
 805e463:	8b 15 14 43 06 08    	mov    edx,DWORD PTR ds:0x8064314
 805e469:	89 50 04             	mov    DWORD PTR [eax+0x4],edx
 805e46c:	8b 15 18 43 06 08    	mov    edx,DWORD PTR ds:0x8064318
 805e472:	89 50 08             	mov    DWORD PTR [eax+0x8],edx
 805e475:	c7 05 34 d4 40 08 6c 	mov    DWORD PTR ds:0x840d434,0x860d46c
 805e47c:	d4 60 08 
 805e47f:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805e486:	8b 15 20 43 06 08    	mov    edx,DWORD PTR ds:0x8064320
 805e48c:	89 10                	mov    DWORD PTR [eax],edx
 805e48e:	8b 15 24 43 06 08    	mov    edx,DWORD PTR ds:0x8064324
 805e494:	89 50 04             	mov    DWORD PTR [eax+0x4],edx
 805e497:	8b 15 28 43 06 08    	mov    edx,DWORD PTR ds:0x8064328
 805e49d:	89 50 08             	mov    DWORD PTR [eax+0x8],edx
 805e4a0:	8b 15 2c 43 06 08    	mov    edx,DWORD PTR ds:0x806432c
 805e4a6:	89 50 0c             	mov    DWORD PTR [eax+0xc],edx
 805e4a9:	8b 15 30 43 06 08    	mov    edx,DWORD PTR ds:0x8064330
 805e4af:	89 50 10             	mov    DWORD PTR [eax+0x10],edx
 805e4b2:	8b 15 34 43 06 08    	mov    edx,DWORD PTR ds:0x8064334
 805e4b8:	89 50 14             	mov    DWORD PTR [eax+0x14],edx
 805e4bb:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 805e4c0:	8b 04 85 10 d4 40 08 	mov    eax,DWORD PTR [eax*4+0x840d410]
 805e4c7:	c7 00 00 00 00 00    	mov    DWORD PTR [eax],0x0
 805e4cd:	a1 28 d4 40 08       	mov    eax,ds:0x840d428
 805e4d2:	ba cd e4 05 88       	mov    edx,0x8805e4cd
 805e4d7:	a3 b0 d2 20 08       	mov    ds:0x820d2b0,eax
 805e4dc:	89 15 b4 d2 20 08    	mov    DWORD PTR ds:0x820d2b4,edx
 805e4e2:	b8 00 00 00 00       	mov    eax,0x0
 805e4e7:	b9 00 00 00 00       	mov    ecx,0x0
 805e4ec:	ba 00 00 00 00       	mov    edx,0x0
 805e4f1:	a0 b0 d2 20 08       	mov    al,ds:0x820d2b0
 805e4f6:	8b 0c 85 c0 78 06 08 	mov    ecx,DWORD PTR [eax*4+0x80678c0]
 805e4fd:	8a 15 b4 d2 20 08    	mov    dl,BYTE PTR ds:0x820d2b4
 805e503:	8a 14 11             	mov    dl,BYTE PTR [ecx+edx*1]
 805e506:	89 15 a0 d2 20 08    	mov    DWORD PTR ds:0x820d2a0,edx
 805e50c:	a0 b1 d2 20 08       	mov    al,ds:0x820d2b1
 805e511:	8b 0c 85 c0 78 06 08 	mov    ecx,DWORD PTR [eax*4+0x80678c0]
 805e518:	8a 15 b5 d2 20 08    	mov    dl,BYTE PTR ds:0x820d2b5
 805e51e:	8a 14 11             	mov    dl,BYTE PTR [ecx+edx*1]
 805e521:	89 15 a4 d2 20 08    	mov    DWORD PTR ds:0x820d2a4,edx
 805e527:	a0 b2 d2 20 08       	mov    al,ds:0x820d2b2
 805e52c:	8b 0c 85 c0 78 06 08 	mov    ecx,DWORD PTR [eax*4+0x80678c0]
 805e533:	8a 15 b6 d2 20 08    	mov    dl,BYTE PTR ds:0x820d2b6
 805e539:	8a 14 11             	mov    dl,BYTE PTR [ecx+edx*1]
 805e53c:	89 15 a8 d2 20 08    	mov    DWORD PTR ds:0x820d2a8,edx
 805e542:	a0 b3 d2 20 08       	mov    al,ds:0x820d2b3
 805e547:	8b 0c 85 c0 78 06 08 	mov    ecx,DWORD PTR [eax*4+0x80678c0]
 805e54e:	8a 15 b7 d2 20 08    	mov    dl,BYTE PTR ds:0x820d2b7
 805e554:	8a 14 11             	mov    dl,BYTE PTR [ecx+edx*1]
 805e557:	89 15 ac d2 20 08    	mov    DWORD PTR ds:0x820d2ac,edx
 805e55d:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 805e562:	8b 15 a4 d2 20 08    	mov    edx,DWORD PTR ds:0x820d2a4
 805e568:	8b 04 85 60 43 06 08 	mov    eax,DWORD PTR [eax*4+0x8064360]
 805e56f:	8b 04 90             	mov    eax,DWORD PTR [eax+edx*4]
 805e572:	a3 a0 d2 20 08       	mov    ds:0x820d2a0,eax
 805e577:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 805e57c:	8b 15 a8 d2 20 08    	mov    edx,DWORD PTR ds:0x820d2a8
 805e582:	8b 04 85 60 43 06 08 	mov    eax,DWORD PTR [eax*4+0x8064360]
 805e589:	8b 04 90             	mov    eax,DWORD PTR [eax+edx*4]
 805e58c:	a3 a0 d2 20 08       	mov    ds:0x820d2a0,eax
 805e591:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 805e596:	8b 15 ac d2 20 08    	mov    edx,DWORD PTR ds:0x820d2ac
 805e59c:	8b 04 85 60 43 06 08 	mov    eax,DWORD PTR [eax*4+0x8064360]
 805e5a3:	8b 04 90             	mov    eax,DWORD PTR [eax+edx*4]
 805e5a6:	a3 a0 d2 20 08       	mov    ds:0x820d2a0,eax
 805e5ab:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 805e5b0:	a3 a0 d2 20 08       	mov    ds:0x820d2a0,eax
 805e5b5:	8b 0d a0 d2 20 08    	mov    ecx,DWORD PTR ds:0x820d2a0
 805e5bb:	c7 05 34 d4 40 08 00 	mov    DWORD PTR ds:0x840d434,0x8064300
 805e5c2:	43 06 08 
 805e5c5:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805e5cc:	8b 15 50 d4 60 08    	mov    edx,DWORD PTR ds:0x860d450
 805e5d2:	89 10                	mov    DWORD PTR [eax],edx
 805e5d4:	c7 05 34 d4 40 08 04 	mov    DWORD PTR ds:0x840d434,0x8064304
 805e5db:	43 06 08 
 805e5de:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805e5e5:	8b 15 54 d4 60 08    	mov    edx,DWORD PTR ds:0x860d454
 805e5eb:	89 10                	mov    DWORD PTR [eax],edx
 805e5ed:	c7 05 34 d4 40 08 08 	mov    DWORD PTR ds:0x840d434,0x8064308
 805e5f4:	43 06 08 
 805e5f7:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805e5fe:	8b 15 58 d4 60 08    	mov    edx,DWORD PTR ds:0x860d458
 805e604:	89 10                	mov    DWORD PTR [eax],edx
 805e606:	c7 05 34 d4 40 08 0c 	mov    DWORD PTR ds:0x840d434,0x806430c
 805e60d:	43 06 08 
 805e610:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805e617:	8b 15 5c d4 60 08    	mov    edx,DWORD PTR ds:0x860d45c
 805e61d:	89 10                	mov    DWORD PTR [eax],edx
 805e61f:	c7 05 34 d4 40 08 10 	mov    DWORD PTR ds:0x840d434,0x8064310
 805e626:	43 06 08 
 805e629:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805e630:	8b 15 60 d4 60 08    	mov    edx,DWORD PTR ds:0x860d460
 805e636:	89 10                	mov    DWORD PTR [eax],edx
 805e638:	c7 05 34 d4 40 08 14 	mov    DWORD PTR ds:0x840d434,0x8064314
 805e63f:	43 06 08 
 805e642:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805e649:	8b 15 64 d4 60 08    	mov    edx,DWORD PTR ds:0x860d464
 805e64f:	89 10                	mov    DWORD PTR [eax],edx
 805e651:	c7 05 34 d4 40 08 18 	mov    DWORD PTR ds:0x840d434,0x8064318
 805e658:	43 06 08 
 805e65b:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805e662:	8b 15 68 d4 60 08    	mov    edx,DWORD PTR ds:0x860d468
 805e668:	89 10                	mov    DWORD PTR [eax],edx
 805e66a:	c7 05 34 d4 40 08 20 	mov    DWORD PTR ds:0x840d434,0x8064320
 805e671:	43 06 08 
 805e674:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805e67b:	8b 15 6c d4 60 08    	mov    edx,DWORD PTR ds:0x860d46c
 805e681:	89 10                	mov    DWORD PTR [eax],edx
 805e683:	8b 15 70 d4 60 08    	mov    edx,DWORD PTR ds:0x860d470
 805e689:	89 50 04             	mov    DWORD PTR [eax+0x4],edx
 805e68c:	c7 05 34 d4 40 08 28 	mov    DWORD PTR ds:0x840d434,0x8064328
 805e693:	43 06 08 
 805e696:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805e69d:	8b 15 74 d4 60 08    	mov    edx,DWORD PTR ds:0x860d474
 805e6a3:	89 10                	mov    DWORD PTR [eax],edx
 805e6a5:	8b 15 78 d4 60 08    	mov    edx,DWORD PTR ds:0x860d478
 805e6ab:	89 50 04             	mov    DWORD PTR [eax+0x4],edx
 805e6ae:	c7 05 34 d4 40 08 30 	mov    DWORD PTR ds:0x840d434,0x8064330
 805e6b5:	43 06 08 
 805e6b8:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805e6bf:	8b 15 7c d4 60 08    	mov    edx,DWORD PTR ds:0x860d47c
 805e6c5:	89 10                	mov    DWORD PTR [eax],edx
 805e6c7:	8b 15 80 d4 60 08    	mov    edx,DWORD PTR ds:0x860d480
 805e6cd:	89 50 04             	mov    DWORD PTR [eax+0x4],edx
 805e6d0:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 805e6d5:	8b 04 85 10 d4 40 08 	mov    eax,DWORD PTR [eax*4+0x840d410]
 805e6dc:	c7 00 01 00 00 00    	mov    DWORD PTR [eax],0x1
 805e6e2:	a1 f4 d3 40 08       	mov    eax,ds:0x840d3f4
 805e6e7:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805e6ed:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805e6f3:	a3 0c 43 06 08       	mov    ds:0x806430c,eax
 805e6f8:	a1 0c 43 06 08       	mov    eax,ds:0x806430c
 805e6fd:	8b 15 18 d4 40 08    	mov    edx,DWORD PTR ds:0x840d418
 805e703:	a3 34 d4 40 08       	mov    ds:0x840d434,eax
 805e708:	8b 04 95 30 d4 40 08 	mov    eax,DWORD PTR [edx*4+0x840d430]
 805e70f:	8b 00                	mov    eax,DWORD PTR [eax]
 805e711:	a3 0c 43 06 08       	mov    ds:0x806430c,eax
 805e716:	c7 05 08 43 06 08 1e 	mov    DWORD PTR ds:0x8064308,0x1e
 805e71d:	00 00 00 
 805e720:	a1 0c 43 06 08       	mov    eax,ds:0x806430c
 805e725:	8b 15 08 43 06 08    	mov    edx,DWORD PTR ds:0x8064308
 805e72b:	b9 1e ec 05 88       	mov    ecx,0x8805ec1e
 805e730:	89 0d c0 d3 20 08    	mov    DWORD PTR ds:0x820d3c0,ecx
 805e736:	a3 b0 d2 20 08       	mov    ds:0x820d2b0,eax
 805e73b:	89 15 b4 d2 20 08    	mov    DWORD PTR ds:0x820d2b4,edx
 805e741:	89 15 50 d3 20 08    	mov    DWORD PTR ds:0x820d350,edx
 805e747:	b8 00 00 00 00       	mov    eax,0x0
 805e74c:	b9 00 00 00 00       	mov    ecx,0x0
 805e751:	c7 05 c0 d2 20 08 01 	mov    DWORD PTR ds:0x820d2c0,0x1
 805e758:	00 00 00 
 805e75b:	66 a1 b0 d2 20 08    	mov    ax,ds:0x820d2b0
 805e761:	66 8b 0d b4 d2 20 08 	mov    cx,WORD PTR ds:0x820d2b4
 805e768:	66 8b 0c 4d 10 83 17 	mov    cx,WORD PTR [ecx*2+0x8178310]
 805e76f:	08 
 805e770:	8b 14 85 f0 81 07 08 	mov    edx,DWORD PTR [eax*4+0x80781f0]
 805e777:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 805e77a:	8b 14 95 f0 81 07 08 	mov    edx,DWORD PTR [edx*4+0x80781f0]
 805e781:	8b 0d c0 d2 20 08    	mov    ecx,DWORD PTR ds:0x820d2c0
 805e787:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 805e78a:	66 89 15 b8 d2 20 08 	mov    WORD PTR ds:0x820d2b8,dx
 805e791:	89 15 be d2 20 08    	mov    DWORD PTR ds:0x820d2be,edx
 805e797:	66 a1 b2 d2 20 08    	mov    ax,ds:0x820d2b2
 805e79d:	66 8b 0d b6 d2 20 08 	mov    cx,WORD PTR ds:0x820d2b6
 805e7a4:	66 8b 0c 4d 10 83 17 	mov    cx,WORD PTR [ecx*2+0x8178310]
 805e7ab:	08 
 805e7ac:	8b 14 85 f0 81 07 08 	mov    edx,DWORD PTR [eax*4+0x80781f0]
 805e7b3:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 805e7b6:	8b 14 95 f0 81 07 08 	mov    edx,DWORD PTR [edx*4+0x80781f0]
 805e7bd:	8b 0d c0 d2 20 08    	mov    ecx,DWORD PTR ds:0x820d2c0
 805e7c3:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 805e7c6:	66 89 15 ba d2 20 08 	mov    WORD PTR ds:0x820d2ba,dx
 805e7cd:	89 15 be d2 20 08    	mov    DWORD PTR ds:0x820d2be,edx
 805e7d3:	a1 50 d3 20 08       	mov    eax,ds:0x820d350
 805e7d8:	a3 b4 d2 20 08       	mov    ds:0x820d2b4,eax
 805e7dd:	b8 00 00 00 00       	mov    eax,0x0
 805e7e2:	a0 c0 d2 20 08       	mov    al,ds:0x820d2c0
 805e7e7:	8a 80 d0 45 06 08    	mov    al,BYTE PTR [eax+0x80645d0]
 805e7ed:	a2 bc d3 20 08       	mov    ds:0x820d3bc,al
 805e7f2:	a0 bb d2 20 08       	mov    al,ds:0x820d2bb
 805e7f7:	8b 04 85 50 64 06 08 	mov    eax,DWORD PTR [eax*4+0x8066450]
 805e7fe:	a2 b4 d3 20 08       	mov    ds:0x820d3b4,al
 805e803:	b8 00 00 00 00       	mov    eax,0x0
 805e808:	ba 00 00 00 00       	mov    edx,0x0
 805e80d:	8a 15 b8 d2 20 08    	mov    dl,BYTE PTR ds:0x820d2b8
 805e813:	8a 84 02 c0 43 06 08 	mov    al,BYTE PTR [edx+eax*1+0x80643c0]
 805e81a:	8a 15 b9 d2 20 08    	mov    dl,BYTE PTR ds:0x820d2b9
 805e820:	8a 84 02 c0 43 06 08 	mov    al,BYTE PTR [edx+eax*1+0x80643c0]
 805e827:	8a 15 ba d2 20 08    	mov    dl,BYTE PTR ds:0x820d2ba
 805e82d:	8a 84 02 c0 43 06 08 	mov    al,BYTE PTR [edx+eax*1+0x80643c0]
 805e834:	8a 15 bb d2 20 08    	mov    dl,BYTE PTR ds:0x820d2bb
 805e83a:	8a 84 02 c0 43 06 08 	mov    al,BYTE PTR [edx+eax*1+0x80643c0]
 805e841:	8a 80 d0 45 06 08    	mov    al,BYTE PTR [eax+0x80645d0]
 805e847:	a2 b0 d3 20 08       	mov    ds:0x820d3b0,al
 805e84c:	ba 40 d2 20 08       	mov    edx,0x820d240
 805e851:	a0 b3 d2 20 08       	mov    al,ds:0x820d2b3
 805e856:	8b 04 85 50 64 06 08 	mov    eax,DWORD PTR [eax*4+0x8066450]
 805e85d:	8b 14 82             	mov    edx,DWORD PTR [edx+eax*4]
 805e860:	a0 b7 d2 20 08       	mov    al,ds:0x820d2b7
 805e865:	8b 04 85 50 64 06 08 	mov    eax,DWORD PTR [eax*4+0x8066450]
 805e86c:	8b 14 82             	mov    edx,DWORD PTR [edx+eax*4]
 805e86f:	a0 bb d2 20 08       	mov    al,ds:0x820d2bb
 805e874:	8b 04 85 50 64 06 08 	mov    eax,DWORD PTR [eax*4+0x8066450]
 805e87b:	8b 14 82             	mov    edx,DWORD PTR [edx+eax*4]
 805e87e:	8b 12                	mov    edx,DWORD PTR [edx]
 805e880:	88 15 b8 d3 20 08    	mov    BYTE PTR ds:0x820d3b8,dl
 805e886:	a1 b0 d3 20 08       	mov    eax,ds:0x820d3b0
 805e88b:	8b 15 18 d4 40 08    	mov    edx,DWORD PTR ds:0x840d418
 805e891:	8b 04 85 60 43 06 08 	mov    eax,DWORD PTR [eax*4+0x8064360]
 805e898:	8b 04 90             	mov    eax,DWORD PTR [eax+edx*4]
 805e89b:	a3 a0 d2 20 08       	mov    ds:0x820d2a0,eax
 805e8a0:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 805e8a5:	8b 04 85 20 d4 40 08 	mov    eax,DWORD PTR [eax*4+0x840d420]
 805e8ac:	8b 15 c0 d3 20 08    	mov    edx,DWORD PTR ds:0x820d3c0
 805e8b2:	89 10                	mov    DWORD PTR [eax],edx
 805e8b4:	8b 0d a0 d2 20 08    	mov    ecx,DWORD PTR ds:0x820d2a0
 805e8ba:	c7 05 34 d4 40 08 50 	mov    DWORD PTR ds:0x840d434,0x860d450
 805e8c1:	d4 60 08 
 805e8c4:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805e8cb:	8b 15 00 43 06 08    	mov    edx,DWORD PTR ds:0x8064300
 805e8d1:	89 10                	mov    DWORD PTR [eax],edx
 805e8d3:	8b 15 04 43 06 08    	mov    edx,DWORD PTR ds:0x8064304
 805e8d9:	89 50 04             	mov    DWORD PTR [eax+0x4],edx
 805e8dc:	8b 15 08 43 06 08    	mov    edx,DWORD PTR ds:0x8064308
 805e8e2:	89 50 08             	mov    DWORD PTR [eax+0x8],edx
 805e8e5:	8b 15 0c 43 06 08    	mov    edx,DWORD PTR ds:0x806430c
 805e8eb:	89 50 0c             	mov    DWORD PTR [eax+0xc],edx
 805e8ee:	c7 05 34 d4 40 08 60 	mov    DWORD PTR ds:0x840d434,0x860d460
 805e8f5:	d4 60 08 
 805e8f8:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805e8ff:	8b 15 10 43 06 08    	mov    edx,DWORD PTR ds:0x8064310
 805e905:	89 10                	mov    DWORD PTR [eax],edx
 805e907:	8b 15 14 43 06 08    	mov    edx,DWORD PTR ds:0x8064314
 805e90d:	89 50 04             	mov    DWORD PTR [eax+0x4],edx
 805e910:	8b 15 18 43 06 08    	mov    edx,DWORD PTR ds:0x8064318
 805e916:	89 50 08             	mov    DWORD PTR [eax+0x8],edx
 805e919:	c7 05 34 d4 40 08 6c 	mov    DWORD PTR ds:0x840d434,0x860d46c
 805e920:	d4 60 08 
 805e923:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805e92a:	8b 15 20 43 06 08    	mov    edx,DWORD PTR ds:0x8064320
 805e930:	89 10                	mov    DWORD PTR [eax],edx
 805e932:	8b 15 24 43 06 08    	mov    edx,DWORD PTR ds:0x8064324
 805e938:	89 50 04             	mov    DWORD PTR [eax+0x4],edx
 805e93b:	8b 15 28 43 06 08    	mov    edx,DWORD PTR ds:0x8064328
 805e941:	89 50 08             	mov    DWORD PTR [eax+0x8],edx
 805e944:	8b 15 2c 43 06 08    	mov    edx,DWORD PTR ds:0x806432c
 805e94a:	89 50 0c             	mov    DWORD PTR [eax+0xc],edx
 805e94d:	8b 15 30 43 06 08    	mov    edx,DWORD PTR ds:0x8064330
 805e953:	89 50 10             	mov    DWORD PTR [eax+0x10],edx
 805e956:	8b 15 34 43 06 08    	mov    edx,DWORD PTR ds:0x8064334
 805e95c:	89 50 14             	mov    DWORD PTR [eax+0x14],edx
 805e95f:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 805e964:	8b 04 85 10 d4 40 08 	mov    eax,DWORD PTR [eax*4+0x840d410]
 805e96b:	c7 00 00 00 00 00    	mov    DWORD PTR [eax],0x0
 805e971:	b8 e3 41 06 08       	mov    eax,0x80641e3
 805e976:	a3 0c 43 06 08       	mov    ds:0x806430c,eax
 805e97b:	a1 0c 43 06 08       	mov    eax,ds:0x806430c
 805e980:	89 c0                	mov    eax,eax
 805e982:	a3 d0 d3 20 08       	mov    ds:0x820d3d0,eax
 805e987:	b8 f0 d3 40 08       	mov    eax,0x840d3f0
 805e98c:	8b 15 18 d4 40 08    	mov    edx,DWORD PTR ds:0x840d418
 805e992:	a3 34 d4 40 08       	mov    ds:0x840d434,eax
 805e997:	8b 04 95 30 d4 40 08 	mov    eax,DWORD PTR [edx*4+0x840d430]
 805e99e:	8b 15 f0 d3 40 08    	mov    edx,DWORD PTR ds:0x840d3f0
 805e9a4:	8b 92 98 ff df ff    	mov    edx,DWORD PTR [edx-0x200068]
 805e9aa:	89 10                	mov    DWORD PTR [eax],edx
 805e9ac:	a1 f0 d3 40 08       	mov    eax,ds:0x840d3f0
 805e9b1:	8b 15 18 d4 40 08    	mov    edx,DWORD PTR ds:0x840d418
 805e9b7:	a3 34 d4 40 08       	mov    ds:0x840d434,eax
 805e9bc:	8b 04 95 30 d4 40 08 	mov    eax,DWORD PTR [edx*4+0x840d430]
 805e9c3:	8b 15 d0 d3 20 08    	mov    edx,DWORD PTR ds:0x820d3d0
 805e9c9:	89 10                	mov    DWORD PTR [eax],edx
 805e9cb:	b8 cb ea 05 88       	mov    eax,0x8805eacb
 805e9d0:	a3 b0 d2 20 08       	mov    ds:0x820d2b0,eax
 805e9d5:	c7 05 b4 d2 20 08 00 	mov    DWORD PTR ds:0x820d2b4,0x80000000
 805e9dc:	00 00 80 
 805e9df:	b8 00 00 00 00       	mov    eax,0x0
 805e9e4:	b9 00 00 00 00       	mov    ecx,0x0
 805e9e9:	c7 05 c0 d2 20 08 00 	mov    DWORD PTR ds:0x820d2c0,0x0
 805e9f0:	00 00 00 
 805e9f3:	66 a1 b0 d2 20 08    	mov    ax,ds:0x820d2b0
 805e9f9:	66 8b 0d b4 d2 20 08 	mov    cx,WORD PTR ds:0x820d2b4
 805ea00:	8b 14 85 f0 81 07 08 	mov    edx,DWORD PTR [eax*4+0x80781f0]
 805ea07:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 805ea0a:	66 8b 0d c2 d2 20 08 	mov    cx,WORD PTR ds:0x820d2c2
 805ea11:	8b 14 95 f0 81 07 08 	mov    edx,DWORD PTR [edx*4+0x80781f0]
 805ea18:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 805ea1b:	66 89 15 b8 d2 20 08 	mov    WORD PTR ds:0x820d2b8,dx
 805ea22:	89 15 c0 d2 20 08    	mov    DWORD PTR ds:0x820d2c0,edx
 805ea28:	66 a1 b2 d2 20 08    	mov    ax,ds:0x820d2b2
 805ea2e:	66 8b 0d b6 d2 20 08 	mov    cx,WORD PTR ds:0x820d2b6
 805ea35:	8b 14 85 f0 81 07 08 	mov    edx,DWORD PTR [eax*4+0x80781f0]
 805ea3c:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 805ea3f:	66 8b 0d c2 d2 20 08 	mov    cx,WORD PTR ds:0x820d2c2
 805ea46:	8b 14 95 f0 81 07 08 	mov    edx,DWORD PTR [edx*4+0x80781f0]
 805ea4d:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 805ea50:	66 89 15 ba d2 20 08 	mov    WORD PTR ds:0x820d2ba,dx
 805ea57:	89 15 c0 d2 20 08    	mov    DWORD PTR ds:0x820d2c0,edx
 805ea5d:	a1 b8 d2 20 08       	mov    eax,ds:0x820d2b8
 805ea62:	89 c0                	mov    eax,eax
 805ea64:	a3 d0 d3 20 08       	mov    ds:0x820d3d0,eax
 805ea69:	b8 f0 d3 40 08       	mov    eax,0x840d3f0
 805ea6e:	8b 15 18 d4 40 08    	mov    edx,DWORD PTR ds:0x840d418
 805ea74:	a3 34 d4 40 08       	mov    ds:0x840d434,eax
 805ea79:	8b 04 95 30 d4 40 08 	mov    eax,DWORD PTR [edx*4+0x840d430]
 805ea80:	8b 15 f0 d3 40 08    	mov    edx,DWORD PTR ds:0x840d3f0
 805ea86:	8b 92 98 ff df ff    	mov    edx,DWORD PTR [edx-0x200068]
 805ea8c:	89 10                	mov    DWORD PTR [eax],edx
 805ea8e:	a1 f0 d3 40 08       	mov    eax,ds:0x840d3f0
 805ea93:	8b 15 18 d4 40 08    	mov    edx,DWORD PTR ds:0x840d418
 805ea99:	a3 34 d4 40 08       	mov    ds:0x840d434,eax
 805ea9e:	8b 04 95 30 d4 40 08 	mov    eax,DWORD PTR [edx*4+0x840d430]
 805eaa5:	8b 15 d0 d3 20 08    	mov    edx,DWORD PTR ds:0x820d3d0
 805eaab:	89 10                	mov    DWORD PTR [eax],edx
 805eaad:	8b 25 f0 d3 40 08    	mov    esp,DWORD PTR ds:0x840d3f0
 805eab3:	c7 05 94 d4 60 08 50 	mov    DWORD PTR ds:0x860d494,0x8049050
 805eaba:	90 04 08 
 805eabd:	a1 18 d4 40 08       	mov    eax,ds:0x840d418
 805eac2:	8b 04 85 98 d4 60 08 	mov    eax,DWORD PTR [eax*4+0x860d498]
 805eac9:	8b 00                	mov    eax,DWORD PTR [eax]
 805eacb:	a3 00 43 06 08       	mov    ds:0x8064300,eax
 805ead0:	a1 f0 d3 40 08       	mov    eax,ds:0x840d3f0
 805ead5:	8b 10                	mov    edx,DWORD PTR [eax]
 805ead7:	89 15 d0 d3 20 08    	mov    DWORD PTR ds:0x820d3d0,edx
 805eadd:	b8 f0 d3 40 08       	mov    eax,0x840d3f0
 805eae2:	8b 15 18 d4 40 08    	mov    edx,DWORD PTR ds:0x840d418
 805eae8:	a3 34 d4 40 08       	mov    ds:0x840d434,eax
 805eaed:	8b 04 95 30 d4 40 08 	mov    eax,DWORD PTR [edx*4+0x840d430]
 805eaf4:	8b 15 f0 d3 40 08    	mov    edx,DWORD PTR ds:0x840d3f0
 805eafa:	8b 92 a0 ff df ff    	mov    edx,DWORD PTR [edx-0x200060]
 805eb00:	89 10                	mov    DWORD PTR [eax],edx
 805eb02:	8b 15 d0 d3 20 08    	mov    edx,DWORD PTR ds:0x820d3d0
 805eb08:	89 d0                	mov    eax,edx
 805eb0a:	a1 f0 d3 40 08       	mov    eax,ds:0x840d3f0
 805eb0f:	8b 80 a0 ff df ff    	mov    eax,DWORD PTR [eax-0x200060]
 805eb15:	a3 d0 d3 20 08       	mov    ds:0x820d3d0,eax
 805eb1a:	b8 f0 d3 40 08       	mov    eax,0x840d3f0
 805eb1f:	8b 15 18 d4 40 08    	mov    edx,DWORD PTR ds:0x840d418
 805eb25:	a3 34 d4 40 08       	mov    ds:0x840d434,eax
 805eb2a:	8b 04 95 30 d4 40 08 	mov    eax,DWORD PTR [edx*4+0x840d430]
 805eb31:	8b 15 d0 d3 20 08    	mov    edx,DWORD PTR ds:0x820d3d0
 805eb37:	89 10                	mov    DWORD PTR [eax],edx
 805eb39:	c7 05 00 43 06 08 01 	mov    DWORD PTR ds:0x8064300,0x1
 805eb40:	00 00 00 
 805eb43:	b8 8f 24 06 88       	mov    eax,0x8806248f
 805eb48:	a3 c0 d3 20 08       	mov    ds:0x820d3c0,eax
 805eb4d:	a1 18 d4 40 08       	mov    eax,ds:0x840d418
 805eb52:	8b 04 85 20 d4 40 08 	mov    eax,DWORD PTR [eax*4+0x840d420]
 805eb59:	8b 15 c0 d3 20 08    	mov    edx,DWORD PTR ds:0x820d3c0
 805eb5f:	89 10                	mov    DWORD PTR [eax],edx
 805eb61:	8b 0d 18 d4 40 08    	mov    ecx,DWORD PTR ds:0x840d418
 805eb67:	c7 05 34 d4 40 08 50 	mov    DWORD PTR ds:0x840d434,0x860d450
 805eb6e:	d4 60 08 
 805eb71:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805eb78:	8b 15 00 43 06 08    	mov    edx,DWORD PTR ds:0x8064300
 805eb7e:	89 10                	mov    DWORD PTR [eax],edx
 805eb80:	8b 15 04 43 06 08    	mov    edx,DWORD PTR ds:0x8064304
 805eb86:	89 50 04             	mov    DWORD PTR [eax+0x4],edx
 805eb89:	8b 15 08 43 06 08    	mov    edx,DWORD PTR ds:0x8064308
 805eb8f:	89 50 08             	mov    DWORD PTR [eax+0x8],edx
 805eb92:	8b 15 0c 43 06 08    	mov    edx,DWORD PTR ds:0x806430c
 805eb98:	89 50 0c             	mov    DWORD PTR [eax+0xc],edx
 805eb9b:	c7 05 34 d4 40 08 60 	mov    DWORD PTR ds:0x840d434,0x860d460
 805eba2:	d4 60 08 
 805eba5:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805ebac:	8b 15 10 43 06 08    	mov    edx,DWORD PTR ds:0x8064310
 805ebb2:	89 10                	mov    DWORD PTR [eax],edx
 805ebb4:	8b 15 14 43 06 08    	mov    edx,DWORD PTR ds:0x8064314
 805ebba:	89 50 04             	mov    DWORD PTR [eax+0x4],edx
 805ebbd:	8b 15 18 43 06 08    	mov    edx,DWORD PTR ds:0x8064318
 805ebc3:	89 50 08             	mov    DWORD PTR [eax+0x8],edx
 805ebc6:	c7 05 34 d4 40 08 6c 	mov    DWORD PTR ds:0x840d434,0x860d46c
 805ebcd:	d4 60 08 
 805ebd0:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805ebd7:	8b 15 20 43 06 08    	mov    edx,DWORD PTR ds:0x8064320
 805ebdd:	89 10                	mov    DWORD PTR [eax],edx
 805ebdf:	8b 15 24 43 06 08    	mov    edx,DWORD PTR ds:0x8064324
 805ebe5:	89 50 04             	mov    DWORD PTR [eax+0x4],edx
 805ebe8:	8b 15 28 43 06 08    	mov    edx,DWORD PTR ds:0x8064328
 805ebee:	89 50 08             	mov    DWORD PTR [eax+0x8],edx
 805ebf1:	8b 15 2c 43 06 08    	mov    edx,DWORD PTR ds:0x806432c
 805ebf7:	89 50 0c             	mov    DWORD PTR [eax+0xc],edx
 805ebfa:	8b 15 30 43 06 08    	mov    edx,DWORD PTR ds:0x8064330
 805ec00:	89 50 10             	mov    DWORD PTR [eax+0x10],edx
 805ec03:	8b 15 34 43 06 08    	mov    edx,DWORD PTR ds:0x8064334
 805ec09:	89 50 14             	mov    DWORD PTR [eax+0x14],edx
 805ec0c:	a1 18 d4 40 08       	mov    eax,ds:0x840d418
 805ec11:	8b 04 85 10 d4 40 08 	mov    eax,DWORD PTR [eax*4+0x840d410]
 805ec18:	c7 00 00 00 00 00    	mov    DWORD PTR [eax],0x0
 805ec1e:	a1 28 d4 40 08       	mov    eax,ds:0x840d428
 805ec23:	ba 1e ec 05 88       	mov    edx,0x8805ec1e
 805ec28:	a3 b0 d2 20 08       	mov    ds:0x820d2b0,eax
 805ec2d:	89 15 b4 d2 20 08    	mov    DWORD PTR ds:0x820d2b4,edx
 805ec33:	b8 00 00 00 00       	mov    eax,0x0
 805ec38:	b9 00 00 00 00       	mov    ecx,0x0
 805ec3d:	ba 00 00 00 00       	mov    edx,0x0
 805ec42:	a0 b0 d2 20 08       	mov    al,ds:0x820d2b0
 805ec47:	8b 0c 85 c0 78 06 08 	mov    ecx,DWORD PTR [eax*4+0x80678c0]
 805ec4e:	8a 15 b4 d2 20 08    	mov    dl,BYTE PTR ds:0x820d2b4
 805ec54:	8a 14 11             	mov    dl,BYTE PTR [ecx+edx*1]
 805ec57:	89 15 a0 d2 20 08    	mov    DWORD PTR ds:0x820d2a0,edx
 805ec5d:	a0 b1 d2 20 08       	mov    al,ds:0x820d2b1
 805ec62:	8b 0c 85 c0 78 06 08 	mov    ecx,DWORD PTR [eax*4+0x80678c0]
 805ec69:	8a 15 b5 d2 20 08    	mov    dl,BYTE PTR ds:0x820d2b5
 805ec6f:	8a 14 11             	mov    dl,BYTE PTR [ecx+edx*1]
 805ec72:	89 15 a4 d2 20 08    	mov    DWORD PTR ds:0x820d2a4,edx
 805ec78:	a0 b2 d2 20 08       	mov    al,ds:0x820d2b2
 805ec7d:	8b 0c 85 c0 78 06 08 	mov    ecx,DWORD PTR [eax*4+0x80678c0]
 805ec84:	8a 15 b6 d2 20 08    	mov    dl,BYTE PTR ds:0x820d2b6
 805ec8a:	8a 14 11             	mov    dl,BYTE PTR [ecx+edx*1]
 805ec8d:	89 15 a8 d2 20 08    	mov    DWORD PTR ds:0x820d2a8,edx
 805ec93:	a0 b3 d2 20 08       	mov    al,ds:0x820d2b3
 805ec98:	8b 0c 85 c0 78 06 08 	mov    ecx,DWORD PTR [eax*4+0x80678c0]
 805ec9f:	8a 15 b7 d2 20 08    	mov    dl,BYTE PTR ds:0x820d2b7
 805eca5:	8a 14 11             	mov    dl,BYTE PTR [ecx+edx*1]
 805eca8:	89 15 ac d2 20 08    	mov    DWORD PTR ds:0x820d2ac,edx
 805ecae:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 805ecb3:	8b 15 a4 d2 20 08    	mov    edx,DWORD PTR ds:0x820d2a4
 805ecb9:	8b 04 85 60 43 06 08 	mov    eax,DWORD PTR [eax*4+0x8064360]
 805ecc0:	8b 04 90             	mov    eax,DWORD PTR [eax+edx*4]
 805ecc3:	a3 a0 d2 20 08       	mov    ds:0x820d2a0,eax
 805ecc8:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 805eccd:	8b 15 a8 d2 20 08    	mov    edx,DWORD PTR ds:0x820d2a8
 805ecd3:	8b 04 85 60 43 06 08 	mov    eax,DWORD PTR [eax*4+0x8064360]
 805ecda:	8b 04 90             	mov    eax,DWORD PTR [eax+edx*4]
 805ecdd:	a3 a0 d2 20 08       	mov    ds:0x820d2a0,eax
 805ece2:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 805ece7:	8b 15 ac d2 20 08    	mov    edx,DWORD PTR ds:0x820d2ac
 805eced:	8b 04 85 60 43 06 08 	mov    eax,DWORD PTR [eax*4+0x8064360]
 805ecf4:	8b 04 90             	mov    eax,DWORD PTR [eax+edx*4]
 805ecf7:	a3 a0 d2 20 08       	mov    ds:0x820d2a0,eax
 805ecfc:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 805ed01:	a3 a0 d2 20 08       	mov    ds:0x820d2a0,eax
 805ed06:	8b 0d a0 d2 20 08    	mov    ecx,DWORD PTR ds:0x820d2a0
 805ed0c:	c7 05 34 d4 40 08 00 	mov    DWORD PTR ds:0x840d434,0x8064300
 805ed13:	43 06 08 
 805ed16:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805ed1d:	8b 15 50 d4 60 08    	mov    edx,DWORD PTR ds:0x860d450
 805ed23:	89 10                	mov    DWORD PTR [eax],edx
 805ed25:	c7 05 34 d4 40 08 04 	mov    DWORD PTR ds:0x840d434,0x8064304
 805ed2c:	43 06 08 
 805ed2f:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805ed36:	8b 15 54 d4 60 08    	mov    edx,DWORD PTR ds:0x860d454
 805ed3c:	89 10                	mov    DWORD PTR [eax],edx
 805ed3e:	c7 05 34 d4 40 08 08 	mov    DWORD PTR ds:0x840d434,0x8064308
 805ed45:	43 06 08 
 805ed48:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805ed4f:	8b 15 58 d4 60 08    	mov    edx,DWORD PTR ds:0x860d458
 805ed55:	89 10                	mov    DWORD PTR [eax],edx
 805ed57:	c7 05 34 d4 40 08 0c 	mov    DWORD PTR ds:0x840d434,0x806430c
 805ed5e:	43 06 08 
 805ed61:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805ed68:	8b 15 5c d4 60 08    	mov    edx,DWORD PTR ds:0x860d45c
 805ed6e:	89 10                	mov    DWORD PTR [eax],edx
 805ed70:	c7 05 34 d4 40 08 10 	mov    DWORD PTR ds:0x840d434,0x8064310
 805ed77:	43 06 08 
 805ed7a:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805ed81:	8b 15 60 d4 60 08    	mov    edx,DWORD PTR ds:0x860d460
 805ed87:	89 10                	mov    DWORD PTR [eax],edx
 805ed89:	c7 05 34 d4 40 08 14 	mov    DWORD PTR ds:0x840d434,0x8064314
 805ed90:	43 06 08 
 805ed93:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805ed9a:	8b 15 64 d4 60 08    	mov    edx,DWORD PTR ds:0x860d464
 805eda0:	89 10                	mov    DWORD PTR [eax],edx
 805eda2:	c7 05 34 d4 40 08 18 	mov    DWORD PTR ds:0x840d434,0x8064318
 805eda9:	43 06 08 
 805edac:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805edb3:	8b 15 68 d4 60 08    	mov    edx,DWORD PTR ds:0x860d468
 805edb9:	89 10                	mov    DWORD PTR [eax],edx
 805edbb:	c7 05 34 d4 40 08 20 	mov    DWORD PTR ds:0x840d434,0x8064320
 805edc2:	43 06 08 
 805edc5:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805edcc:	8b 15 6c d4 60 08    	mov    edx,DWORD PTR ds:0x860d46c
 805edd2:	89 10                	mov    DWORD PTR [eax],edx
 805edd4:	8b 15 70 d4 60 08    	mov    edx,DWORD PTR ds:0x860d470
 805edda:	89 50 04             	mov    DWORD PTR [eax+0x4],edx
 805eddd:	c7 05 34 d4 40 08 28 	mov    DWORD PTR ds:0x840d434,0x8064328
 805ede4:	43 06 08 
 805ede7:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805edee:	8b 15 74 d4 60 08    	mov    edx,DWORD PTR ds:0x860d474
 805edf4:	89 10                	mov    DWORD PTR [eax],edx
 805edf6:	8b 15 78 d4 60 08    	mov    edx,DWORD PTR ds:0x860d478
 805edfc:	89 50 04             	mov    DWORD PTR [eax+0x4],edx
 805edff:	c7 05 34 d4 40 08 30 	mov    DWORD PTR ds:0x840d434,0x8064330
 805ee06:	43 06 08 
 805ee09:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805ee10:	8b 15 7c d4 60 08    	mov    edx,DWORD PTR ds:0x860d47c
 805ee16:	89 10                	mov    DWORD PTR [eax],edx
 805ee18:	8b 15 80 d4 60 08    	mov    edx,DWORD PTR ds:0x860d480
 805ee1e:	89 50 04             	mov    DWORD PTR [eax+0x4],edx
 805ee21:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 805ee26:	8b 04 85 10 d4 40 08 	mov    eax,DWORD PTR [eax*4+0x840d410]
 805ee2d:	c7 00 01 00 00 00    	mov    DWORD PTR [eax],0x1
 805ee33:	c7 05 0c 43 06 08 00 	mov    DWORD PTR ds:0x806430c,0x0
 805ee3a:	00 00 00 
 805ee3d:	a1 f4 d3 40 08       	mov    eax,ds:0x840d3f4
 805ee42:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805ee48:	8b 15 18 d4 40 08    	mov    edx,DWORD PTR ds:0x840d418
 805ee4e:	a3 34 d4 40 08       	mov    ds:0x840d434,eax
 805ee53:	8b 04 95 30 d4 40 08 	mov    eax,DWORD PTR [edx*4+0x840d430]
 805ee5a:	8b 15 0c 43 06 08    	mov    edx,DWORD PTR ds:0x806430c
 805ee60:	89 10                	mov    DWORD PTR [eax],edx
 805ee62:	b8 47 f8 05 88       	mov    eax,0x8805f847
 805ee67:	a3 c0 d3 20 08       	mov    ds:0x820d3c0,eax
 805ee6c:	a1 18 d4 40 08       	mov    eax,ds:0x840d418
 805ee71:	8b 04 85 20 d4 40 08 	mov    eax,DWORD PTR [eax*4+0x840d420]
 805ee78:	8b 15 c0 d3 20 08    	mov    edx,DWORD PTR ds:0x820d3c0
 805ee7e:	89 10                	mov    DWORD PTR [eax],edx
 805ee80:	8b 0d 18 d4 40 08    	mov    ecx,DWORD PTR ds:0x840d418
 805ee86:	c7 05 34 d4 40 08 50 	mov    DWORD PTR ds:0x840d434,0x860d450
 805ee8d:	d4 60 08 
 805ee90:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805ee97:	8b 15 00 43 06 08    	mov    edx,DWORD PTR ds:0x8064300
 805ee9d:	89 10                	mov    DWORD PTR [eax],edx
 805ee9f:	8b 15 04 43 06 08    	mov    edx,DWORD PTR ds:0x8064304
 805eea5:	89 50 04             	mov    DWORD PTR [eax+0x4],edx
 805eea8:	8b 15 08 43 06 08    	mov    edx,DWORD PTR ds:0x8064308
 805eeae:	89 50 08             	mov    DWORD PTR [eax+0x8],edx
 805eeb1:	8b 15 0c 43 06 08    	mov    edx,DWORD PTR ds:0x806430c
 805eeb7:	89 50 0c             	mov    DWORD PTR [eax+0xc],edx
 805eeba:	c7 05 34 d4 40 08 60 	mov    DWORD PTR ds:0x840d434,0x860d460
 805eec1:	d4 60 08 
 805eec4:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805eecb:	8b 15 10 43 06 08    	mov    edx,DWORD PTR ds:0x8064310
 805eed1:	89 10                	mov    DWORD PTR [eax],edx
 805eed3:	8b 15 14 43 06 08    	mov    edx,DWORD PTR ds:0x8064314
 805eed9:	89 50 04             	mov    DWORD PTR [eax+0x4],edx
 805eedc:	8b 15 18 43 06 08    	mov    edx,DWORD PTR ds:0x8064318
 805eee2:	89 50 08             	mov    DWORD PTR [eax+0x8],edx
 805eee5:	c7 05 34 d4 40 08 6c 	mov    DWORD PTR ds:0x840d434,0x860d46c
 805eeec:	d4 60 08 
 805eeef:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805eef6:	8b 15 20 43 06 08    	mov    edx,DWORD PTR ds:0x8064320
 805eefc:	89 10                	mov    DWORD PTR [eax],edx
 805eefe:	8b 15 24 43 06 08    	mov    edx,DWORD PTR ds:0x8064324
 805ef04:	89 50 04             	mov    DWORD PTR [eax+0x4],edx
 805ef07:	8b 15 28 43 06 08    	mov    edx,DWORD PTR ds:0x8064328
 805ef0d:	89 50 08             	mov    DWORD PTR [eax+0x8],edx
 805ef10:	8b 15 2c 43 06 08    	mov    edx,DWORD PTR ds:0x806432c
 805ef16:	89 50 0c             	mov    DWORD PTR [eax+0xc],edx
 805ef19:	8b 15 30 43 06 08    	mov    edx,DWORD PTR ds:0x8064330
 805ef1f:	89 50 10             	mov    DWORD PTR [eax+0x10],edx
 805ef22:	8b 15 34 43 06 08    	mov    edx,DWORD PTR ds:0x8064334
 805ef28:	89 50 14             	mov    DWORD PTR [eax+0x14],edx
 805ef2b:	a1 18 d4 40 08       	mov    eax,ds:0x840d418
 805ef30:	8b 04 85 10 d4 40 08 	mov    eax,DWORD PTR [eax*4+0x840d410]
 805ef37:	c7 00 00 00 00 00    	mov    DWORD PTR [eax],0x0
 805ef3d:	a1 28 d4 40 08       	mov    eax,ds:0x840d428
 805ef42:	ba 3d ef 05 88       	mov    edx,0x8805ef3d
 805ef47:	a3 b0 d2 20 08       	mov    ds:0x820d2b0,eax
 805ef4c:	89 15 b4 d2 20 08    	mov    DWORD PTR ds:0x820d2b4,edx
 805ef52:	b8 00 00 00 00       	mov    eax,0x0
 805ef57:	b9 00 00 00 00       	mov    ecx,0x0
 805ef5c:	ba 00 00 00 00       	mov    edx,0x0
 805ef61:	a0 b0 d2 20 08       	mov    al,ds:0x820d2b0
 805ef66:	8b 0c 85 c0 78 06 08 	mov    ecx,DWORD PTR [eax*4+0x80678c0]
 805ef6d:	8a 15 b4 d2 20 08    	mov    dl,BYTE PTR ds:0x820d2b4
 805ef73:	8a 14 11             	mov    dl,BYTE PTR [ecx+edx*1]
 805ef76:	89 15 a0 d2 20 08    	mov    DWORD PTR ds:0x820d2a0,edx
 805ef7c:	a0 b1 d2 20 08       	mov    al,ds:0x820d2b1
 805ef81:	8b 0c 85 c0 78 06 08 	mov    ecx,DWORD PTR [eax*4+0x80678c0]
 805ef88:	8a 15 b5 d2 20 08    	mov    dl,BYTE PTR ds:0x820d2b5
 805ef8e:	8a 14 11             	mov    dl,BYTE PTR [ecx+edx*1]
 805ef91:	89 15 a4 d2 20 08    	mov    DWORD PTR ds:0x820d2a4,edx
 805ef97:	a0 b2 d2 20 08       	mov    al,ds:0x820d2b2
 805ef9c:	8b 0c 85 c0 78 06 08 	mov    ecx,DWORD PTR [eax*4+0x80678c0]
 805efa3:	8a 15 b6 d2 20 08    	mov    dl,BYTE PTR ds:0x820d2b6
 805efa9:	8a 14 11             	mov    dl,BYTE PTR [ecx+edx*1]
 805efac:	89 15 a8 d2 20 08    	mov    DWORD PTR ds:0x820d2a8,edx
 805efb2:	a0 b3 d2 20 08       	mov    al,ds:0x820d2b3
 805efb7:	8b 0c 85 c0 78 06 08 	mov    ecx,DWORD PTR [eax*4+0x80678c0]
 805efbe:	8a 15 b7 d2 20 08    	mov    dl,BYTE PTR ds:0x820d2b7
 805efc4:	8a 14 11             	mov    dl,BYTE PTR [ecx+edx*1]
 805efc7:	89 15 ac d2 20 08    	mov    DWORD PTR ds:0x820d2ac,edx
 805efcd:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 805efd2:	8b 15 a4 d2 20 08    	mov    edx,DWORD PTR ds:0x820d2a4
 805efd8:	8b 04 85 60 43 06 08 	mov    eax,DWORD PTR [eax*4+0x8064360]
 805efdf:	8b 04 90             	mov    eax,DWORD PTR [eax+edx*4]
 805efe2:	a3 a0 d2 20 08       	mov    ds:0x820d2a0,eax
 805efe7:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 805efec:	8b 15 a8 d2 20 08    	mov    edx,DWORD PTR ds:0x820d2a8
 805eff2:	8b 04 85 60 43 06 08 	mov    eax,DWORD PTR [eax*4+0x8064360]
 805eff9:	8b 04 90             	mov    eax,DWORD PTR [eax+edx*4]
 805effc:	a3 a0 d2 20 08       	mov    ds:0x820d2a0,eax
 805f001:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 805f006:	8b 15 ac d2 20 08    	mov    edx,DWORD PTR ds:0x820d2ac
 805f00c:	8b 04 85 60 43 06 08 	mov    eax,DWORD PTR [eax*4+0x8064360]
 805f013:	8b 04 90             	mov    eax,DWORD PTR [eax+edx*4]
 805f016:	a3 a0 d2 20 08       	mov    ds:0x820d2a0,eax
 805f01b:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 805f020:	a3 a0 d2 20 08       	mov    ds:0x820d2a0,eax
 805f025:	8b 0d a0 d2 20 08    	mov    ecx,DWORD PTR ds:0x820d2a0
 805f02b:	c7 05 34 d4 40 08 00 	mov    DWORD PTR ds:0x840d434,0x8064300
 805f032:	43 06 08 
 805f035:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805f03c:	8b 15 50 d4 60 08    	mov    edx,DWORD PTR ds:0x860d450
 805f042:	89 10                	mov    DWORD PTR [eax],edx
 805f044:	c7 05 34 d4 40 08 04 	mov    DWORD PTR ds:0x840d434,0x8064304
 805f04b:	43 06 08 
 805f04e:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805f055:	8b 15 54 d4 60 08    	mov    edx,DWORD PTR ds:0x860d454
 805f05b:	89 10                	mov    DWORD PTR [eax],edx
 805f05d:	c7 05 34 d4 40 08 08 	mov    DWORD PTR ds:0x840d434,0x8064308
 805f064:	43 06 08 
 805f067:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805f06e:	8b 15 58 d4 60 08    	mov    edx,DWORD PTR ds:0x860d458
 805f074:	89 10                	mov    DWORD PTR [eax],edx
 805f076:	c7 05 34 d4 40 08 0c 	mov    DWORD PTR ds:0x840d434,0x806430c
 805f07d:	43 06 08 
 805f080:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805f087:	8b 15 5c d4 60 08    	mov    edx,DWORD PTR ds:0x860d45c
 805f08d:	89 10                	mov    DWORD PTR [eax],edx
 805f08f:	c7 05 34 d4 40 08 10 	mov    DWORD PTR ds:0x840d434,0x8064310
 805f096:	43 06 08 
 805f099:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805f0a0:	8b 15 60 d4 60 08    	mov    edx,DWORD PTR ds:0x860d460
 805f0a6:	89 10                	mov    DWORD PTR [eax],edx
 805f0a8:	c7 05 34 d4 40 08 14 	mov    DWORD PTR ds:0x840d434,0x8064314
 805f0af:	43 06 08 
 805f0b2:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805f0b9:	8b 15 64 d4 60 08    	mov    edx,DWORD PTR ds:0x860d464
 805f0bf:	89 10                	mov    DWORD PTR [eax],edx
 805f0c1:	c7 05 34 d4 40 08 18 	mov    DWORD PTR ds:0x840d434,0x8064318
 805f0c8:	43 06 08 
 805f0cb:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805f0d2:	8b 15 68 d4 60 08    	mov    edx,DWORD PTR ds:0x860d468
 805f0d8:	89 10                	mov    DWORD PTR [eax],edx
 805f0da:	c7 05 34 d4 40 08 20 	mov    DWORD PTR ds:0x840d434,0x8064320
 805f0e1:	43 06 08 
 805f0e4:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805f0eb:	8b 15 6c d4 60 08    	mov    edx,DWORD PTR ds:0x860d46c
 805f0f1:	89 10                	mov    DWORD PTR [eax],edx
 805f0f3:	8b 15 70 d4 60 08    	mov    edx,DWORD PTR ds:0x860d470
 805f0f9:	89 50 04             	mov    DWORD PTR [eax+0x4],edx
 805f0fc:	c7 05 34 d4 40 08 28 	mov    DWORD PTR ds:0x840d434,0x8064328
 805f103:	43 06 08 
 805f106:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805f10d:	8b 15 74 d4 60 08    	mov    edx,DWORD PTR ds:0x860d474
 805f113:	89 10                	mov    DWORD PTR [eax],edx
 805f115:	8b 15 78 d4 60 08    	mov    edx,DWORD PTR ds:0x860d478
 805f11b:	89 50 04             	mov    DWORD PTR [eax+0x4],edx
 805f11e:	c7 05 34 d4 40 08 30 	mov    DWORD PTR ds:0x840d434,0x8064330
 805f125:	43 06 08 
 805f128:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805f12f:	8b 15 7c d4 60 08    	mov    edx,DWORD PTR ds:0x860d47c
 805f135:	89 10                	mov    DWORD PTR [eax],edx
 805f137:	8b 15 80 d4 60 08    	mov    edx,DWORD PTR ds:0x860d480
 805f13d:	89 50 04             	mov    DWORD PTR [eax+0x4],edx
 805f140:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 805f145:	8b 04 85 10 d4 40 08 	mov    eax,DWORD PTR [eax*4+0x840d410]
 805f14c:	c7 00 01 00 00 00    	mov    DWORD PTR [eax],0x1
 805f152:	a1 f4 d3 40 08       	mov    eax,ds:0x840d3f4
 805f157:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f15d:	a3 0c 43 06 08       	mov    ds:0x806430c,eax
 805f162:	a1 0c 43 06 08       	mov    eax,ds:0x806430c
 805f167:	8b 15 18 d4 40 08    	mov    edx,DWORD PTR ds:0x840d418
 805f16d:	a3 34 d4 40 08       	mov    ds:0x840d434,eax
 805f172:	8b 04 95 30 d4 40 08 	mov    eax,DWORD PTR [edx*4+0x840d430]
 805f179:	8b 00                	mov    eax,DWORD PTR [eax]
 805f17b:	a3 0c 43 06 08       	mov    ds:0x806430c,eax
 805f180:	a1 f4 d3 40 08       	mov    eax,ds:0x840d3f4
 805f185:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f18b:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f191:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f197:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f19d:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f1a3:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f1a9:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f1af:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f1b5:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f1bb:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f1c1:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f1c7:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f1cd:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f1d3:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f1d9:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f1df:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f1e5:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f1eb:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f1f1:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f1f7:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f1fd:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f203:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f209:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f20f:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f215:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f21b:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f221:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f227:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f22d:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f233:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f239:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f23f:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f245:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f24b:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f251:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f257:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f25d:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f263:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f269:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f26f:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f275:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f27b:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f281:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f287:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f28d:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f293:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f299:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f29f:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f2a5:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f2ab:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f2b1:	a3 08 43 06 08       	mov    ds:0x8064308,eax
 805f2b6:	a1 0c 43 06 08       	mov    eax,ds:0x806430c
 805f2bb:	8b 15 08 43 06 08    	mov    edx,DWORD PTR ds:0x8064308
 805f2c1:	a3 b0 d2 20 08       	mov    ds:0x820d2b0,eax
 805f2c6:	89 15 b4 d2 20 08    	mov    DWORD PTR ds:0x820d2b4,edx
 805f2cc:	b8 00 00 00 00       	mov    eax,0x0
 805f2d1:	b9 00 00 00 00       	mov    ecx,0x0
 805f2d6:	c7 05 c0 d2 20 08 00 	mov    DWORD PTR ds:0x820d2c0,0x0
 805f2dd:	00 00 00 
 805f2e0:	66 a1 b0 d2 20 08    	mov    ax,ds:0x820d2b0
 805f2e6:	66 8b 0d b4 d2 20 08 	mov    cx,WORD PTR ds:0x820d2b4
 805f2ed:	8b 14 85 f0 81 07 08 	mov    edx,DWORD PTR [eax*4+0x80781f0]
 805f2f4:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 805f2f7:	66 8b 0d c2 d2 20 08 	mov    cx,WORD PTR ds:0x820d2c2
 805f2fe:	8b 14 95 f0 81 07 08 	mov    edx,DWORD PTR [edx*4+0x80781f0]
 805f305:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 805f308:	66 89 15 b8 d2 20 08 	mov    WORD PTR ds:0x820d2b8,dx
 805f30f:	89 15 c0 d2 20 08    	mov    DWORD PTR ds:0x820d2c0,edx
 805f315:	66 a1 b2 d2 20 08    	mov    ax,ds:0x820d2b2
 805f31b:	66 8b 0d b6 d2 20 08 	mov    cx,WORD PTR ds:0x820d2b6
 805f322:	8b 14 85 f0 81 07 08 	mov    edx,DWORD PTR [eax*4+0x80781f0]
 805f329:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 805f32c:	66 8b 0d c2 d2 20 08 	mov    cx,WORD PTR ds:0x820d2c2
 805f333:	8b 14 95 f0 81 07 08 	mov    edx,DWORD PTR [edx*4+0x80781f0]
 805f33a:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 805f33d:	66 89 15 ba d2 20 08 	mov    WORD PTR ds:0x820d2ba,dx
 805f344:	89 15 c0 d2 20 08    	mov    DWORD PTR ds:0x820d2c0,edx
 805f34a:	a1 b8 d2 20 08       	mov    eax,ds:0x820d2b8
 805f34f:	a3 08 43 06 08       	mov    ds:0x8064308,eax
 805f354:	a1 f4 d3 40 08       	mov    eax,ds:0x840d3f4
 805f359:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f35f:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f365:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f36b:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f371:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f377:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f37d:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f383:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f389:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f38f:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f395:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f39b:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f3a1:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f3a7:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f3ad:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f3b3:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f3b9:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f3bf:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f3c5:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f3cb:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f3d1:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f3d7:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f3dd:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f3e3:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f3e9:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f3ef:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f3f5:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f3fb:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f401:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f407:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f40d:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f413:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f419:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f41f:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f425:	a3 04 43 06 08       	mov    ds:0x8064304,eax
 805f42a:	a1 0c 43 06 08       	mov    eax,ds:0x806430c
 805f42f:	8b 15 04 43 06 08    	mov    edx,DWORD PTR ds:0x8064304
 805f435:	a3 b0 d2 20 08       	mov    ds:0x820d2b0,eax
 805f43a:	89 15 b4 d2 20 08    	mov    DWORD PTR ds:0x820d2b4,edx
 805f440:	b8 00 00 00 00       	mov    eax,0x0
 805f445:	b9 00 00 00 00       	mov    ecx,0x0
 805f44a:	c7 05 c0 d2 20 08 00 	mov    DWORD PTR ds:0x820d2c0,0x0
 805f451:	00 00 00 
 805f454:	66 a1 b0 d2 20 08    	mov    ax,ds:0x820d2b0
 805f45a:	66 8b 0d b4 d2 20 08 	mov    cx,WORD PTR ds:0x820d2b4
 805f461:	8b 14 85 f0 81 07 08 	mov    edx,DWORD PTR [eax*4+0x80781f0]
 805f468:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 805f46b:	66 8b 0d c2 d2 20 08 	mov    cx,WORD PTR ds:0x820d2c2
 805f472:	8b 14 95 f0 81 07 08 	mov    edx,DWORD PTR [edx*4+0x80781f0]
 805f479:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 805f47c:	66 89 15 b8 d2 20 08 	mov    WORD PTR ds:0x820d2b8,dx
 805f483:	89 15 c0 d2 20 08    	mov    DWORD PTR ds:0x820d2c0,edx
 805f489:	66 a1 b2 d2 20 08    	mov    ax,ds:0x820d2b2
 805f48f:	66 8b 0d b6 d2 20 08 	mov    cx,WORD PTR ds:0x820d2b6
 805f496:	8b 14 85 f0 81 07 08 	mov    edx,DWORD PTR [eax*4+0x80781f0]
 805f49d:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 805f4a0:	66 8b 0d c2 d2 20 08 	mov    cx,WORD PTR ds:0x820d2c2
 805f4a7:	8b 14 95 f0 81 07 08 	mov    edx,DWORD PTR [edx*4+0x80781f0]
 805f4ae:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 805f4b1:	66 89 15 ba d2 20 08 	mov    WORD PTR ds:0x820d2ba,dx
 805f4b8:	89 15 c0 d2 20 08    	mov    DWORD PTR ds:0x820d2c0,edx
 805f4be:	a1 b8 d2 20 08       	mov    eax,ds:0x820d2b8
 805f4c3:	a3 0c 43 06 08       	mov    ds:0x806430c,eax
 805f4c8:	a1 0c 43 06 08       	mov    eax,ds:0x806430c
 805f4cd:	8b 15 18 d4 40 08    	mov    edx,DWORD PTR ds:0x840d418
 805f4d3:	a3 34 d4 40 08       	mov    ds:0x840d434,eax
 805f4d8:	8b 04 95 30 d4 40 08 	mov    eax,DWORD PTR [edx*4+0x840d430]
 805f4df:	ba 00 00 00 00       	mov    edx,0x0
 805f4e4:	8a 10                	mov    dl,BYTE PTR [eax]
 805f4e6:	89 15 00 43 06 08    	mov    DWORD PTR ds:0x8064300,edx
 805f4ec:	ba 00 00 00 00       	mov    edx,0x0
 805f4f1:	8a 15 00 43 06 08    	mov    dl,BYTE PTR ds:0x8064300
 805f4f7:	8b 14 95 30 ce 20 08 	mov    edx,DWORD PTR [edx*4+0x820ce30]
 805f4fe:	89 15 0c 43 06 08    	mov    DWORD PTR ds:0x806430c,edx
 805f504:	a1 0c 43 06 08       	mov    eax,ds:0x806430c
 805f509:	a3 0c 43 06 08       	mov    ds:0x806430c,eax
 805f50e:	a1 0c 43 06 08       	mov    eax,ds:0x806430c
 805f513:	a3 00 43 06 08       	mov    ds:0x8064300,eax
 805f518:	a1 08 43 06 08       	mov    eax,ds:0x8064308
 805f51d:	8b 15 18 d4 40 08    	mov    edx,DWORD PTR ds:0x840d418
 805f523:	a3 34 d4 40 08       	mov    ds:0x840d434,eax
 805f528:	8b 04 95 30 d4 40 08 	mov    eax,DWORD PTR [edx*4+0x840d430]
 805f52f:	8a 15 00 43 06 08    	mov    dl,BYTE PTR ds:0x8064300
 805f535:	88 10                	mov    BYTE PTR [eax],dl
 805f537:	a1 28 d4 40 08       	mov    eax,ds:0x840d428
 805f53c:	ba 37 f5 05 88       	mov    edx,0x8805f537
 805f541:	a3 b0 d2 20 08       	mov    ds:0x820d2b0,eax
 805f546:	89 15 b4 d2 20 08    	mov    DWORD PTR ds:0x820d2b4,edx
 805f54c:	b8 00 00 00 00       	mov    eax,0x0
 805f551:	b9 00 00 00 00       	mov    ecx,0x0
 805f556:	ba 00 00 00 00       	mov    edx,0x0
 805f55b:	a0 b0 d2 20 08       	mov    al,ds:0x820d2b0
 805f560:	8b 0c 85 c0 78 06 08 	mov    ecx,DWORD PTR [eax*4+0x80678c0]
 805f567:	8a 15 b4 d2 20 08    	mov    dl,BYTE PTR ds:0x820d2b4
 805f56d:	8a 14 11             	mov    dl,BYTE PTR [ecx+edx*1]
 805f570:	89 15 a0 d2 20 08    	mov    DWORD PTR ds:0x820d2a0,edx
 805f576:	a0 b1 d2 20 08       	mov    al,ds:0x820d2b1
 805f57b:	8b 0c 85 c0 78 06 08 	mov    ecx,DWORD PTR [eax*4+0x80678c0]
 805f582:	8a 15 b5 d2 20 08    	mov    dl,BYTE PTR ds:0x820d2b5
 805f588:	8a 14 11             	mov    dl,BYTE PTR [ecx+edx*1]
 805f58b:	89 15 a4 d2 20 08    	mov    DWORD PTR ds:0x820d2a4,edx
 805f591:	a0 b2 d2 20 08       	mov    al,ds:0x820d2b2
 805f596:	8b 0c 85 c0 78 06 08 	mov    ecx,DWORD PTR [eax*4+0x80678c0]
 805f59d:	8a 15 b6 d2 20 08    	mov    dl,BYTE PTR ds:0x820d2b6
 805f5a3:	8a 14 11             	mov    dl,BYTE PTR [ecx+edx*1]
 805f5a6:	89 15 a8 d2 20 08    	mov    DWORD PTR ds:0x820d2a8,edx
 805f5ac:	a0 b3 d2 20 08       	mov    al,ds:0x820d2b3
 805f5b1:	8b 0c 85 c0 78 06 08 	mov    ecx,DWORD PTR [eax*4+0x80678c0]
 805f5b8:	8a 15 b7 d2 20 08    	mov    dl,BYTE PTR ds:0x820d2b7
 805f5be:	8a 14 11             	mov    dl,BYTE PTR [ecx+edx*1]
 805f5c1:	89 15 ac d2 20 08    	mov    DWORD PTR ds:0x820d2ac,edx
 805f5c7:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 805f5cc:	8b 15 a4 d2 20 08    	mov    edx,DWORD PTR ds:0x820d2a4
 805f5d2:	8b 04 85 60 43 06 08 	mov    eax,DWORD PTR [eax*4+0x8064360]
 805f5d9:	8b 04 90             	mov    eax,DWORD PTR [eax+edx*4]
 805f5dc:	a3 a0 d2 20 08       	mov    ds:0x820d2a0,eax
 805f5e1:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 805f5e6:	8b 15 a8 d2 20 08    	mov    edx,DWORD PTR ds:0x820d2a8
 805f5ec:	8b 04 85 60 43 06 08 	mov    eax,DWORD PTR [eax*4+0x8064360]
 805f5f3:	8b 04 90             	mov    eax,DWORD PTR [eax+edx*4]
 805f5f6:	a3 a0 d2 20 08       	mov    ds:0x820d2a0,eax
 805f5fb:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 805f600:	8b 15 ac d2 20 08    	mov    edx,DWORD PTR ds:0x820d2ac
 805f606:	8b 04 85 60 43 06 08 	mov    eax,DWORD PTR [eax*4+0x8064360]
 805f60d:	8b 04 90             	mov    eax,DWORD PTR [eax+edx*4]
 805f610:	a3 a0 d2 20 08       	mov    ds:0x820d2a0,eax
 805f615:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 805f61a:	a3 a0 d2 20 08       	mov    ds:0x820d2a0,eax
 805f61f:	8b 0d a0 d2 20 08    	mov    ecx,DWORD PTR ds:0x820d2a0
 805f625:	c7 05 34 d4 40 08 00 	mov    DWORD PTR ds:0x840d434,0x8064300
 805f62c:	43 06 08 
 805f62f:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805f636:	8b 15 50 d4 60 08    	mov    edx,DWORD PTR ds:0x860d450
 805f63c:	89 10                	mov    DWORD PTR [eax],edx
 805f63e:	c7 05 34 d4 40 08 04 	mov    DWORD PTR ds:0x840d434,0x8064304
 805f645:	43 06 08 
 805f648:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805f64f:	8b 15 54 d4 60 08    	mov    edx,DWORD PTR ds:0x860d454
 805f655:	89 10                	mov    DWORD PTR [eax],edx
 805f657:	c7 05 34 d4 40 08 08 	mov    DWORD PTR ds:0x840d434,0x8064308
 805f65e:	43 06 08 
 805f661:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805f668:	8b 15 58 d4 60 08    	mov    edx,DWORD PTR ds:0x860d458
 805f66e:	89 10                	mov    DWORD PTR [eax],edx
 805f670:	c7 05 34 d4 40 08 0c 	mov    DWORD PTR ds:0x840d434,0x806430c
 805f677:	43 06 08 
 805f67a:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805f681:	8b 15 5c d4 60 08    	mov    edx,DWORD PTR ds:0x860d45c
 805f687:	89 10                	mov    DWORD PTR [eax],edx
 805f689:	c7 05 34 d4 40 08 10 	mov    DWORD PTR ds:0x840d434,0x8064310
 805f690:	43 06 08 
 805f693:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805f69a:	8b 15 60 d4 60 08    	mov    edx,DWORD PTR ds:0x860d460
 805f6a0:	89 10                	mov    DWORD PTR [eax],edx
 805f6a2:	c7 05 34 d4 40 08 14 	mov    DWORD PTR ds:0x840d434,0x8064314
 805f6a9:	43 06 08 
 805f6ac:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805f6b3:	8b 15 64 d4 60 08    	mov    edx,DWORD PTR ds:0x860d464
 805f6b9:	89 10                	mov    DWORD PTR [eax],edx
 805f6bb:	c7 05 34 d4 40 08 18 	mov    DWORD PTR ds:0x840d434,0x8064318
 805f6c2:	43 06 08 
 805f6c5:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805f6cc:	8b 15 68 d4 60 08    	mov    edx,DWORD PTR ds:0x860d468
 805f6d2:	89 10                	mov    DWORD PTR [eax],edx
 805f6d4:	c7 05 34 d4 40 08 20 	mov    DWORD PTR ds:0x840d434,0x8064320
 805f6db:	43 06 08 
 805f6de:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805f6e5:	8b 15 6c d4 60 08    	mov    edx,DWORD PTR ds:0x860d46c
 805f6eb:	89 10                	mov    DWORD PTR [eax],edx
 805f6ed:	8b 15 70 d4 60 08    	mov    edx,DWORD PTR ds:0x860d470
 805f6f3:	89 50 04             	mov    DWORD PTR [eax+0x4],edx
 805f6f6:	c7 05 34 d4 40 08 28 	mov    DWORD PTR ds:0x840d434,0x8064328
 805f6fd:	43 06 08 
 805f700:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805f707:	8b 15 74 d4 60 08    	mov    edx,DWORD PTR ds:0x860d474
 805f70d:	89 10                	mov    DWORD PTR [eax],edx
 805f70f:	8b 15 78 d4 60 08    	mov    edx,DWORD PTR ds:0x860d478
 805f715:	89 50 04             	mov    DWORD PTR [eax+0x4],edx
 805f718:	c7 05 34 d4 40 08 30 	mov    DWORD PTR ds:0x840d434,0x8064330
 805f71f:	43 06 08 
 805f722:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805f729:	8b 15 7c d4 60 08    	mov    edx,DWORD PTR ds:0x860d47c
 805f72f:	89 10                	mov    DWORD PTR [eax],edx
 805f731:	8b 15 80 d4 60 08    	mov    edx,DWORD PTR ds:0x860d480
 805f737:	89 50 04             	mov    DWORD PTR [eax+0x4],edx
 805f73a:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 805f73f:	8b 04 85 10 d4 40 08 	mov    eax,DWORD PTR [eax*4+0x840d410]
 805f746:	c7 00 01 00 00 00    	mov    DWORD PTR [eax],0x1
 805f74c:	a1 f4 d3 40 08       	mov    eax,ds:0x840d3f4
 805f751:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f757:	a3 0c 43 06 08       	mov    ds:0x806430c,eax
 805f75c:	a1 0c 43 06 08       	mov    eax,ds:0x806430c
 805f761:	8b 15 18 d4 40 08    	mov    edx,DWORD PTR ds:0x840d418
 805f767:	a3 34 d4 40 08       	mov    ds:0x840d434,eax
 805f76c:	8b 04 95 30 d4 40 08 	mov    eax,DWORD PTR [edx*4+0x840d430]
 805f773:	8b 00                	mov    eax,DWORD PTR [eax]
 805f775:	a3 0c 43 06 08       	mov    ds:0x806430c,eax
 805f77a:	c7 05 08 43 06 08 01 	mov    DWORD PTR ds:0x8064308,0x1
 805f781:	00 00 00 
 805f784:	a1 0c 43 06 08       	mov    eax,ds:0x806430c
 805f789:	8b 15 08 43 06 08    	mov    edx,DWORD PTR ds:0x8064308
 805f78f:	a3 b0 d2 20 08       	mov    ds:0x820d2b0,eax
 805f794:	89 15 b4 d2 20 08    	mov    DWORD PTR ds:0x820d2b4,edx
 805f79a:	b8 00 00 00 00       	mov    eax,0x0
 805f79f:	b9 00 00 00 00       	mov    ecx,0x0
 805f7a4:	c7 05 c0 d2 20 08 00 	mov    DWORD PTR ds:0x820d2c0,0x0
 805f7ab:	00 00 00 
 805f7ae:	66 a1 b0 d2 20 08    	mov    ax,ds:0x820d2b0
 805f7b4:	66 8b 0d b4 d2 20 08 	mov    cx,WORD PTR ds:0x820d2b4
 805f7bb:	8b 14 85 f0 81 07 08 	mov    edx,DWORD PTR [eax*4+0x80781f0]
 805f7c2:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 805f7c5:	66 8b 0d c2 d2 20 08 	mov    cx,WORD PTR ds:0x820d2c2
 805f7cc:	8b 14 95 f0 81 07 08 	mov    edx,DWORD PTR [edx*4+0x80781f0]
 805f7d3:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 805f7d6:	66 89 15 b8 d2 20 08 	mov    WORD PTR ds:0x820d2b8,dx
 805f7dd:	89 15 c0 d2 20 08    	mov    DWORD PTR ds:0x820d2c0,edx
 805f7e3:	66 a1 b2 d2 20 08    	mov    ax,ds:0x820d2b2
 805f7e9:	66 8b 0d b6 d2 20 08 	mov    cx,WORD PTR ds:0x820d2b6
 805f7f0:	8b 14 85 f0 81 07 08 	mov    edx,DWORD PTR [eax*4+0x80781f0]
 805f7f7:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 805f7fa:	66 8b 0d c2 d2 20 08 	mov    cx,WORD PTR ds:0x820d2c2
 805f801:	8b 14 95 f0 81 07 08 	mov    edx,DWORD PTR [edx*4+0x80781f0]
 805f808:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 805f80b:	66 89 15 ba d2 20 08 	mov    WORD PTR ds:0x820d2ba,dx
 805f812:	89 15 c0 d2 20 08    	mov    DWORD PTR ds:0x820d2c0,edx
 805f818:	a1 b8 d2 20 08       	mov    eax,ds:0x820d2b8
 805f81d:	a3 0c 43 06 08       	mov    ds:0x806430c,eax
 805f822:	a1 f4 d3 40 08       	mov    eax,ds:0x840d3f4
 805f827:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805f82d:	8b 15 18 d4 40 08    	mov    edx,DWORD PTR ds:0x840d418
 805f833:	a3 34 d4 40 08       	mov    ds:0x840d434,eax
 805f838:	8b 04 95 30 d4 40 08 	mov    eax,DWORD PTR [edx*4+0x840d430]
 805f83f:	8b 15 0c 43 06 08    	mov    edx,DWORD PTR ds:0x806430c
 805f845:	89 10                	mov    DWORD PTR [eax],edx
 805f847:	a1 28 d4 40 08       	mov    eax,ds:0x840d428
 805f84c:	ba 47 f8 05 88       	mov    edx,0x8805f847
 805f851:	a3 b0 d2 20 08       	mov    ds:0x820d2b0,eax
 805f856:	89 15 b4 d2 20 08    	mov    DWORD PTR ds:0x820d2b4,edx
 805f85c:	b8 00 00 00 00       	mov    eax,0x0
 805f861:	b9 00 00 00 00       	mov    ecx,0x0
 805f866:	ba 00 00 00 00       	mov    edx,0x0
 805f86b:	a0 b0 d2 20 08       	mov    al,ds:0x820d2b0
 805f870:	8b 0c 85 c0 78 06 08 	mov    ecx,DWORD PTR [eax*4+0x80678c0]
 805f877:	8a 15 b4 d2 20 08    	mov    dl,BYTE PTR ds:0x820d2b4
 805f87d:	8a 14 11             	mov    dl,BYTE PTR [ecx+edx*1]
 805f880:	89 15 a0 d2 20 08    	mov    DWORD PTR ds:0x820d2a0,edx
 805f886:	a0 b1 d2 20 08       	mov    al,ds:0x820d2b1
 805f88b:	8b 0c 85 c0 78 06 08 	mov    ecx,DWORD PTR [eax*4+0x80678c0]
 805f892:	8a 15 b5 d2 20 08    	mov    dl,BYTE PTR ds:0x820d2b5
 805f898:	8a 14 11             	mov    dl,BYTE PTR [ecx+edx*1]
 805f89b:	89 15 a4 d2 20 08    	mov    DWORD PTR ds:0x820d2a4,edx
 805f8a1:	a0 b2 d2 20 08       	mov    al,ds:0x820d2b2
 805f8a6:	8b 0c 85 c0 78 06 08 	mov    ecx,DWORD PTR [eax*4+0x80678c0]
 805f8ad:	8a 15 b6 d2 20 08    	mov    dl,BYTE PTR ds:0x820d2b6
 805f8b3:	8a 14 11             	mov    dl,BYTE PTR [ecx+edx*1]
 805f8b6:	89 15 a8 d2 20 08    	mov    DWORD PTR ds:0x820d2a8,edx
 805f8bc:	a0 b3 d2 20 08       	mov    al,ds:0x820d2b3
 805f8c1:	8b 0c 85 c0 78 06 08 	mov    ecx,DWORD PTR [eax*4+0x80678c0]
 805f8c8:	8a 15 b7 d2 20 08    	mov    dl,BYTE PTR ds:0x820d2b7
 805f8ce:	8a 14 11             	mov    dl,BYTE PTR [ecx+edx*1]
 805f8d1:	89 15 ac d2 20 08    	mov    DWORD PTR ds:0x820d2ac,edx
 805f8d7:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 805f8dc:	8b 15 a4 d2 20 08    	mov    edx,DWORD PTR ds:0x820d2a4
 805f8e2:	8b 04 85 60 43 06 08 	mov    eax,DWORD PTR [eax*4+0x8064360]
 805f8e9:	8b 04 90             	mov    eax,DWORD PTR [eax+edx*4]
 805f8ec:	a3 a0 d2 20 08       	mov    ds:0x820d2a0,eax
 805f8f1:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 805f8f6:	8b 15 a8 d2 20 08    	mov    edx,DWORD PTR ds:0x820d2a8
 805f8fc:	8b 04 85 60 43 06 08 	mov    eax,DWORD PTR [eax*4+0x8064360]
 805f903:	8b 04 90             	mov    eax,DWORD PTR [eax+edx*4]
 805f906:	a3 a0 d2 20 08       	mov    ds:0x820d2a0,eax
 805f90b:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 805f910:	8b 15 ac d2 20 08    	mov    edx,DWORD PTR ds:0x820d2ac
 805f916:	8b 04 85 60 43 06 08 	mov    eax,DWORD PTR [eax*4+0x8064360]
 805f91d:	8b 04 90             	mov    eax,DWORD PTR [eax+edx*4]
 805f920:	a3 a0 d2 20 08       	mov    ds:0x820d2a0,eax
 805f925:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 805f92a:	a3 a0 d2 20 08       	mov    ds:0x820d2a0,eax
 805f92f:	8b 0d a0 d2 20 08    	mov    ecx,DWORD PTR ds:0x820d2a0
 805f935:	c7 05 34 d4 40 08 00 	mov    DWORD PTR ds:0x840d434,0x8064300
 805f93c:	43 06 08 
 805f93f:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805f946:	8b 15 50 d4 60 08    	mov    edx,DWORD PTR ds:0x860d450
 805f94c:	89 10                	mov    DWORD PTR [eax],edx
 805f94e:	c7 05 34 d4 40 08 04 	mov    DWORD PTR ds:0x840d434,0x8064304
 805f955:	43 06 08 
 805f958:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805f95f:	8b 15 54 d4 60 08    	mov    edx,DWORD PTR ds:0x860d454
 805f965:	89 10                	mov    DWORD PTR [eax],edx
 805f967:	c7 05 34 d4 40 08 08 	mov    DWORD PTR ds:0x840d434,0x8064308
 805f96e:	43 06 08 
 805f971:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805f978:	8b 15 58 d4 60 08    	mov    edx,DWORD PTR ds:0x860d458
 805f97e:	89 10                	mov    DWORD PTR [eax],edx
 805f980:	c7 05 34 d4 40 08 0c 	mov    DWORD PTR ds:0x840d434,0x806430c
 805f987:	43 06 08 
 805f98a:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805f991:	8b 15 5c d4 60 08    	mov    edx,DWORD PTR ds:0x860d45c
 805f997:	89 10                	mov    DWORD PTR [eax],edx
 805f999:	c7 05 34 d4 40 08 10 	mov    DWORD PTR ds:0x840d434,0x8064310
 805f9a0:	43 06 08 
 805f9a3:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805f9aa:	8b 15 60 d4 60 08    	mov    edx,DWORD PTR ds:0x860d460
 805f9b0:	89 10                	mov    DWORD PTR [eax],edx
 805f9b2:	c7 05 34 d4 40 08 14 	mov    DWORD PTR ds:0x840d434,0x8064314
 805f9b9:	43 06 08 
 805f9bc:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805f9c3:	8b 15 64 d4 60 08    	mov    edx,DWORD PTR ds:0x860d464
 805f9c9:	89 10                	mov    DWORD PTR [eax],edx
 805f9cb:	c7 05 34 d4 40 08 18 	mov    DWORD PTR ds:0x840d434,0x8064318
 805f9d2:	43 06 08 
 805f9d5:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805f9dc:	8b 15 68 d4 60 08    	mov    edx,DWORD PTR ds:0x860d468
 805f9e2:	89 10                	mov    DWORD PTR [eax],edx
 805f9e4:	c7 05 34 d4 40 08 20 	mov    DWORD PTR ds:0x840d434,0x8064320
 805f9eb:	43 06 08 
 805f9ee:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805f9f5:	8b 15 6c d4 60 08    	mov    edx,DWORD PTR ds:0x860d46c
 805f9fb:	89 10                	mov    DWORD PTR [eax],edx
 805f9fd:	8b 15 70 d4 60 08    	mov    edx,DWORD PTR ds:0x860d470
 805fa03:	89 50 04             	mov    DWORD PTR [eax+0x4],edx
 805fa06:	c7 05 34 d4 40 08 28 	mov    DWORD PTR ds:0x840d434,0x8064328
 805fa0d:	43 06 08 
 805fa10:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805fa17:	8b 15 74 d4 60 08    	mov    edx,DWORD PTR ds:0x860d474
 805fa1d:	89 10                	mov    DWORD PTR [eax],edx
 805fa1f:	8b 15 78 d4 60 08    	mov    edx,DWORD PTR ds:0x860d478
 805fa25:	89 50 04             	mov    DWORD PTR [eax+0x4],edx
 805fa28:	c7 05 34 d4 40 08 30 	mov    DWORD PTR ds:0x840d434,0x8064330
 805fa2f:	43 06 08 
 805fa32:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805fa39:	8b 15 7c d4 60 08    	mov    edx,DWORD PTR ds:0x860d47c
 805fa3f:	89 10                	mov    DWORD PTR [eax],edx
 805fa41:	8b 15 80 d4 60 08    	mov    edx,DWORD PTR ds:0x860d480
 805fa47:	89 50 04             	mov    DWORD PTR [eax+0x4],edx
 805fa4a:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 805fa4f:	8b 04 85 10 d4 40 08 	mov    eax,DWORD PTR [eax*4+0x840d410]
 805fa56:	c7 00 01 00 00 00    	mov    DWORD PTR [eax],0x1
 805fa5c:	a1 f4 d3 40 08       	mov    eax,ds:0x840d3f4
 805fa61:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805fa67:	a3 0c 43 06 08       	mov    ds:0x806430c,eax
 805fa6c:	a1 0c 43 06 08       	mov    eax,ds:0x806430c
 805fa71:	8b 15 18 d4 40 08    	mov    edx,DWORD PTR ds:0x840d418
 805fa77:	a3 34 d4 40 08       	mov    ds:0x840d434,eax
 805fa7c:	8b 04 95 30 d4 40 08 	mov    eax,DWORD PTR [edx*4+0x840d430]
 805fa83:	8b 00                	mov    eax,DWORD PTR [eax]
 805fa85:	a3 0c 43 06 08       	mov    ds:0x806430c,eax
 805fa8a:	a1 f4 d3 40 08       	mov    eax,ds:0x840d3f4
 805fa8f:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805fa95:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805fa9b:	a3 08 43 06 08       	mov    ds:0x8064308,eax
 805faa0:	a1 08 43 06 08       	mov    eax,ds:0x8064308
 805faa5:	8b 15 18 d4 40 08    	mov    edx,DWORD PTR ds:0x840d418
 805faab:	a3 34 d4 40 08       	mov    ds:0x840d434,eax
 805fab0:	8b 04 95 30 d4 40 08 	mov    eax,DWORD PTR [edx*4+0x840d430]
 805fab7:	8b 00                	mov    eax,DWORD PTR [eax]
 805fab9:	a3 08 43 06 08       	mov    ds:0x8064308,eax
 805fabe:	a1 0c 43 06 08       	mov    eax,ds:0x806430c
 805fac3:	8b 15 08 43 06 08    	mov    edx,DWORD PTR ds:0x8064308
 805fac9:	b9 3d ef 05 88       	mov    ecx,0x8805ef3d
 805face:	89 0d c0 d3 20 08    	mov    DWORD PTR ds:0x820d3c0,ecx
 805fad4:	a3 b0 d2 20 08       	mov    ds:0x820d2b0,eax
 805fad9:	89 15 b4 d2 20 08    	mov    DWORD PTR ds:0x820d2b4,edx
 805fadf:	89 15 50 d3 20 08    	mov    DWORD PTR ds:0x820d350,edx
 805fae5:	b8 00 00 00 00       	mov    eax,0x0
 805faea:	b9 00 00 00 00       	mov    ecx,0x0
 805faef:	c7 05 c0 d2 20 08 01 	mov    DWORD PTR ds:0x820d2c0,0x1
 805faf6:	00 00 00 
 805faf9:	66 a1 b0 d2 20 08    	mov    ax,ds:0x820d2b0
 805faff:	66 8b 0d b4 d2 20 08 	mov    cx,WORD PTR ds:0x820d2b4
 805fb06:	66 8b 0c 4d 10 83 17 	mov    cx,WORD PTR [ecx*2+0x8178310]
 805fb0d:	08 
 805fb0e:	8b 14 85 f0 81 07 08 	mov    edx,DWORD PTR [eax*4+0x80781f0]
 805fb15:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 805fb18:	8b 14 95 f0 81 07 08 	mov    edx,DWORD PTR [edx*4+0x80781f0]
 805fb1f:	8b 0d c0 d2 20 08    	mov    ecx,DWORD PTR ds:0x820d2c0
 805fb25:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 805fb28:	66 89 15 b8 d2 20 08 	mov    WORD PTR ds:0x820d2b8,dx
 805fb2f:	89 15 be d2 20 08    	mov    DWORD PTR ds:0x820d2be,edx
 805fb35:	66 a1 b2 d2 20 08    	mov    ax,ds:0x820d2b2
 805fb3b:	66 8b 0d b6 d2 20 08 	mov    cx,WORD PTR ds:0x820d2b6
 805fb42:	66 8b 0c 4d 10 83 17 	mov    cx,WORD PTR [ecx*2+0x8178310]
 805fb49:	08 
 805fb4a:	8b 14 85 f0 81 07 08 	mov    edx,DWORD PTR [eax*4+0x80781f0]
 805fb51:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 805fb54:	8b 14 95 f0 81 07 08 	mov    edx,DWORD PTR [edx*4+0x80781f0]
 805fb5b:	8b 0d c0 d2 20 08    	mov    ecx,DWORD PTR ds:0x820d2c0
 805fb61:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 805fb64:	66 89 15 ba d2 20 08 	mov    WORD PTR ds:0x820d2ba,dx
 805fb6b:	89 15 be d2 20 08    	mov    DWORD PTR ds:0x820d2be,edx
 805fb71:	a1 50 d3 20 08       	mov    eax,ds:0x820d350
 805fb76:	a3 b4 d2 20 08       	mov    ds:0x820d2b4,eax
 805fb7b:	b8 00 00 00 00       	mov    eax,0x0
 805fb80:	a0 c0 d2 20 08       	mov    al,ds:0x820d2c0
 805fb85:	8a 80 d0 45 06 08    	mov    al,BYTE PTR [eax+0x80645d0]
 805fb8b:	a2 bc d3 20 08       	mov    ds:0x820d3bc,al
 805fb90:	a0 bb d2 20 08       	mov    al,ds:0x820d2bb
 805fb95:	8b 04 85 50 64 06 08 	mov    eax,DWORD PTR [eax*4+0x8066450]
 805fb9c:	a2 b4 d3 20 08       	mov    ds:0x820d3b4,al
 805fba1:	b8 00 00 00 00       	mov    eax,0x0
 805fba6:	ba 00 00 00 00       	mov    edx,0x0
 805fbab:	8a 15 b8 d2 20 08    	mov    dl,BYTE PTR ds:0x820d2b8
 805fbb1:	8a 84 02 c0 43 06 08 	mov    al,BYTE PTR [edx+eax*1+0x80643c0]
 805fbb8:	8a 15 b9 d2 20 08    	mov    dl,BYTE PTR ds:0x820d2b9
 805fbbe:	8a 84 02 c0 43 06 08 	mov    al,BYTE PTR [edx+eax*1+0x80643c0]
 805fbc5:	8a 15 ba d2 20 08    	mov    dl,BYTE PTR ds:0x820d2ba
 805fbcb:	8a 84 02 c0 43 06 08 	mov    al,BYTE PTR [edx+eax*1+0x80643c0]
 805fbd2:	8a 15 bb d2 20 08    	mov    dl,BYTE PTR ds:0x820d2bb
 805fbd8:	8a 84 02 c0 43 06 08 	mov    al,BYTE PTR [edx+eax*1+0x80643c0]
 805fbdf:	8a 80 d0 45 06 08    	mov    al,BYTE PTR [eax+0x80645d0]
 805fbe5:	a2 b0 d3 20 08       	mov    ds:0x820d3b0,al
 805fbea:	ba 40 d2 20 08       	mov    edx,0x820d240
 805fbef:	a0 b3 d2 20 08       	mov    al,ds:0x820d2b3
 805fbf4:	8b 04 85 50 64 06 08 	mov    eax,DWORD PTR [eax*4+0x8066450]
 805fbfb:	8b 14 82             	mov    edx,DWORD PTR [edx+eax*4]
 805fbfe:	a0 b7 d2 20 08       	mov    al,ds:0x820d2b7
 805fc03:	8b 04 85 50 64 06 08 	mov    eax,DWORD PTR [eax*4+0x8066450]
 805fc0a:	8b 14 82             	mov    edx,DWORD PTR [edx+eax*4]
 805fc0d:	a0 bb d2 20 08       	mov    al,ds:0x820d2bb
 805fc12:	8b 04 85 50 64 06 08 	mov    eax,DWORD PTR [eax*4+0x8066450]
 805fc19:	8b 14 82             	mov    edx,DWORD PTR [edx+eax*4]
 805fc1c:	8b 12                	mov    edx,DWORD PTR [edx]
 805fc1e:	88 15 b8 d3 20 08    	mov    BYTE PTR ds:0x820d3b8,dl
 805fc24:	a1 b4 d3 20 08       	mov    eax,ds:0x820d3b4
 805fc29:	8b 15 b8 d3 20 08    	mov    edx,DWORD PTR ds:0x820d3b8
 805fc2f:	8b 04 85 80 43 06 08 	mov    eax,DWORD PTR [eax*4+0x8064380]
 805fc36:	8b 04 90             	mov    eax,DWORD PTR [eax+edx*4]
 805fc39:	a3 a0 d2 20 08       	mov    ds:0x820d2a0,eax
 805fc3e:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 805fc43:	8b 15 18 d4 40 08    	mov    edx,DWORD PTR ds:0x840d418
 805fc49:	8b 04 85 60 43 06 08 	mov    eax,DWORD PTR [eax*4+0x8064360]
 805fc50:	8b 04 90             	mov    eax,DWORD PTR [eax+edx*4]
 805fc53:	a3 a0 d2 20 08       	mov    ds:0x820d2a0,eax
 805fc58:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 805fc5d:	8b 04 85 20 d4 40 08 	mov    eax,DWORD PTR [eax*4+0x840d420]
 805fc64:	8b 15 c0 d3 20 08    	mov    edx,DWORD PTR ds:0x820d3c0
 805fc6a:	89 10                	mov    DWORD PTR [eax],edx
 805fc6c:	8b 0d a0 d2 20 08    	mov    ecx,DWORD PTR ds:0x820d2a0
 805fc72:	c7 05 34 d4 40 08 50 	mov    DWORD PTR ds:0x840d434,0x860d450
 805fc79:	d4 60 08 
 805fc7c:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805fc83:	8b 15 00 43 06 08    	mov    edx,DWORD PTR ds:0x8064300
 805fc89:	89 10                	mov    DWORD PTR [eax],edx
 805fc8b:	8b 15 04 43 06 08    	mov    edx,DWORD PTR ds:0x8064304
 805fc91:	89 50 04             	mov    DWORD PTR [eax+0x4],edx
 805fc94:	8b 15 08 43 06 08    	mov    edx,DWORD PTR ds:0x8064308
 805fc9a:	89 50 08             	mov    DWORD PTR [eax+0x8],edx
 805fc9d:	8b 15 0c 43 06 08    	mov    edx,DWORD PTR ds:0x806430c
 805fca3:	89 50 0c             	mov    DWORD PTR [eax+0xc],edx
 805fca6:	c7 05 34 d4 40 08 60 	mov    DWORD PTR ds:0x840d434,0x860d460
 805fcad:	d4 60 08 
 805fcb0:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805fcb7:	8b 15 10 43 06 08    	mov    edx,DWORD PTR ds:0x8064310
 805fcbd:	89 10                	mov    DWORD PTR [eax],edx
 805fcbf:	8b 15 14 43 06 08    	mov    edx,DWORD PTR ds:0x8064314
 805fcc5:	89 50 04             	mov    DWORD PTR [eax+0x4],edx
 805fcc8:	8b 15 18 43 06 08    	mov    edx,DWORD PTR ds:0x8064318
 805fcce:	89 50 08             	mov    DWORD PTR [eax+0x8],edx
 805fcd1:	c7 05 34 d4 40 08 6c 	mov    DWORD PTR ds:0x840d434,0x860d46c
 805fcd8:	d4 60 08 
 805fcdb:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 805fce2:	8b 15 20 43 06 08    	mov    edx,DWORD PTR ds:0x8064320
 805fce8:	89 10                	mov    DWORD PTR [eax],edx
 805fcea:	8b 15 24 43 06 08    	mov    edx,DWORD PTR ds:0x8064324
 805fcf0:	89 50 04             	mov    DWORD PTR [eax+0x4],edx
 805fcf3:	8b 15 28 43 06 08    	mov    edx,DWORD PTR ds:0x8064328
 805fcf9:	89 50 08             	mov    DWORD PTR [eax+0x8],edx
 805fcfc:	8b 15 2c 43 06 08    	mov    edx,DWORD PTR ds:0x806432c
 805fd02:	89 50 0c             	mov    DWORD PTR [eax+0xc],edx
 805fd05:	8b 15 30 43 06 08    	mov    edx,DWORD PTR ds:0x8064330
 805fd0b:	89 50 10             	mov    DWORD PTR [eax+0x10],edx
 805fd0e:	8b 15 34 43 06 08    	mov    edx,DWORD PTR ds:0x8064334
 805fd14:	89 50 14             	mov    DWORD PTR [eax+0x14],edx
 805fd17:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 805fd1c:	8b 04 85 10 d4 40 08 	mov    eax,DWORD PTR [eax*4+0x840d410]
 805fd23:	c7 00 00 00 00 00    	mov    DWORD PTR [eax],0x0
 805fd29:	a1 f4 d3 40 08       	mov    eax,ds:0x840d3f4
 805fd2e:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805fd34:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805fd3a:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805fd40:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805fd46:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805fd4c:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805fd52:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805fd58:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805fd5e:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805fd64:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805fd6a:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805fd70:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805fd76:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805fd7c:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805fd82:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805fd88:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805fd8e:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805fd94:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805fd9a:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805fda0:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805fda6:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805fdac:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805fdb2:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805fdb8:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805fdbe:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805fdc4:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805fdca:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805fdd0:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805fdd6:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805fddc:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805fde2:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805fde8:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805fdee:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805fdf4:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805fdfa:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805fe00:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805fe06:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805fe0c:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805fe12:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805fe18:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805fe1e:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805fe24:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805fe2a:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805fe30:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805fe36:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805fe3c:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805fe42:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805fe48:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805fe4e:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805fe54:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805fe5a:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805fe60:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805fe66:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805fe6c:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805fe72:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805fe78:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805fe7e:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805fe84:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805fe8a:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805fe90:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805fe96:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805fe9c:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805fea2:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805fea8:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805feae:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805feb4:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805feba:	a3 0c 43 06 08       	mov    ds:0x806430c,eax
 805febf:	a1 0c 43 06 08       	mov    eax,ds:0x806430c
 805fec4:	89 c0                	mov    eax,eax
 805fec6:	a3 d0 d3 20 08       	mov    ds:0x820d3d0,eax
 805fecb:	b8 f0 d3 40 08       	mov    eax,0x840d3f0
 805fed0:	8b 15 18 d4 40 08    	mov    edx,DWORD PTR ds:0x840d418
 805fed6:	a3 34 d4 40 08       	mov    ds:0x840d434,eax
 805fedb:	8b 04 95 30 d4 40 08 	mov    eax,DWORD PTR [edx*4+0x840d430]
 805fee2:	8b 15 f0 d3 40 08    	mov    edx,DWORD PTR ds:0x840d3f0
 805fee8:	8b 92 98 ff df ff    	mov    edx,DWORD PTR [edx-0x200068]
 805feee:	89 10                	mov    DWORD PTR [eax],edx
 805fef0:	a1 f0 d3 40 08       	mov    eax,ds:0x840d3f0
 805fef5:	8b 15 18 d4 40 08    	mov    edx,DWORD PTR ds:0x840d418
 805fefb:	a3 34 d4 40 08       	mov    ds:0x840d434,eax
 805ff00:	8b 04 95 30 d4 40 08 	mov    eax,DWORD PTR [edx*4+0x840d430]
 805ff07:	8b 15 d0 d3 20 08    	mov    edx,DWORD PTR ds:0x820d3d0
 805ff0d:	89 10                	mov    DWORD PTR [eax],edx
 805ff0f:	a1 f4 d3 40 08       	mov    eax,ds:0x840d3f4
 805ff14:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805ff1a:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805ff20:	a3 0c 43 06 08       	mov    ds:0x806430c,eax
 805ff25:	a1 0c 43 06 08       	mov    eax,ds:0x806430c
 805ff2a:	8b 15 18 d4 40 08    	mov    edx,DWORD PTR ds:0x840d418
 805ff30:	a3 34 d4 40 08       	mov    ds:0x840d434,eax
 805ff35:	8b 04 95 30 d4 40 08 	mov    eax,DWORD PTR [edx*4+0x840d430]
 805ff3c:	8b 00                	mov    eax,DWORD PTR [eax]
 805ff3e:	a3 0c 43 06 08       	mov    ds:0x806430c,eax
 805ff43:	a1 0c 43 06 08       	mov    eax,ds:0x806430c
 805ff48:	89 c0                	mov    eax,eax
 805ff4a:	a3 d0 d3 20 08       	mov    ds:0x820d3d0,eax
 805ff4f:	b8 f0 d3 40 08       	mov    eax,0x840d3f0
 805ff54:	8b 15 18 d4 40 08    	mov    edx,DWORD PTR ds:0x840d418
 805ff5a:	a3 34 d4 40 08       	mov    ds:0x840d434,eax
 805ff5f:	8b 04 95 30 d4 40 08 	mov    eax,DWORD PTR [edx*4+0x840d430]
 805ff66:	8b 15 f0 d3 40 08    	mov    edx,DWORD PTR ds:0x840d3f0
 805ff6c:	8b 92 98 ff df ff    	mov    edx,DWORD PTR [edx-0x200068]
 805ff72:	89 10                	mov    DWORD PTR [eax],edx
 805ff74:	a1 f0 d3 40 08       	mov    eax,ds:0x840d3f0
 805ff79:	8b 15 18 d4 40 08    	mov    edx,DWORD PTR ds:0x840d418
 805ff7f:	a3 34 d4 40 08       	mov    ds:0x840d434,eax
 805ff84:	8b 04 95 30 d4 40 08 	mov    eax,DWORD PTR [edx*4+0x840d430]
 805ff8b:	8b 15 d0 d3 20 08    	mov    edx,DWORD PTR ds:0x820d3d0
 805ff91:	89 10                	mov    DWORD PTR [eax],edx
 805ff93:	a1 f4 d3 40 08       	mov    eax,ds:0x840d3f4
 805ff98:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805ff9e:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805ffa4:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805ffaa:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805ffb0:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805ffb6:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805ffbc:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805ffc2:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805ffc8:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805ffce:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805ffd4:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805ffda:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805ffe0:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805ffe6:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805ffec:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805fff2:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805fff8:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 805fffe:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060004:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 806000a:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060010:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060016:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 806001c:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060022:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060028:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 806002e:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060034:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 806003a:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060040:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060046:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 806004c:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060052:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060058:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 806005e:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060064:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 806006a:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060070:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060076:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 806007c:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060082:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060088:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 806008e:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060094:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 806009a:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 80600a0:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 80600a6:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 80600ac:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 80600b2:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 80600b8:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 80600be:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 80600c4:	a3 0c 43 06 08       	mov    ds:0x806430c,eax
 80600c9:	a1 0c 43 06 08       	mov    eax,ds:0x806430c
 80600ce:	89 c0                	mov    eax,eax
 80600d0:	a3 d0 d3 20 08       	mov    ds:0x820d3d0,eax
 80600d5:	b8 f0 d3 40 08       	mov    eax,0x840d3f0
 80600da:	8b 15 18 d4 40 08    	mov    edx,DWORD PTR ds:0x840d418
 80600e0:	a3 34 d4 40 08       	mov    ds:0x840d434,eax
 80600e5:	8b 04 95 30 d4 40 08 	mov    eax,DWORD PTR [edx*4+0x840d430]
 80600ec:	8b 15 f0 d3 40 08    	mov    edx,DWORD PTR ds:0x840d3f0
 80600f2:	8b 92 98 ff df ff    	mov    edx,DWORD PTR [edx-0x200068]
 80600f8:	89 10                	mov    DWORD PTR [eax],edx
 80600fa:	a1 f0 d3 40 08       	mov    eax,ds:0x840d3f0
 80600ff:	8b 15 18 d4 40 08    	mov    edx,DWORD PTR ds:0x840d418
 8060105:	a3 34 d4 40 08       	mov    ds:0x840d434,eax
 806010a:	8b 04 95 30 d4 40 08 	mov    eax,DWORD PTR [edx*4+0x840d430]
 8060111:	8b 15 d0 d3 20 08    	mov    edx,DWORD PTR ds:0x820d3d0
 8060117:	89 10                	mov    DWORD PTR [eax],edx
 8060119:	b8 44 02 06 88       	mov    eax,0x88060244
 806011e:	89 c0                	mov    eax,eax
 8060120:	a3 d0 d3 20 08       	mov    ds:0x820d3d0,eax
 8060125:	b8 f0 d3 40 08       	mov    eax,0x840d3f0
 806012a:	8b 15 18 d4 40 08    	mov    edx,DWORD PTR ds:0x840d418
 8060130:	a3 34 d4 40 08       	mov    ds:0x840d434,eax
 8060135:	8b 04 95 30 d4 40 08 	mov    eax,DWORD PTR [edx*4+0x840d430]
 806013c:	8b 15 f0 d3 40 08    	mov    edx,DWORD PTR ds:0x840d3f0
 8060142:	8b 92 98 ff df ff    	mov    edx,DWORD PTR [edx-0x200068]
 8060148:	89 10                	mov    DWORD PTR [eax],edx
 806014a:	a1 f0 d3 40 08       	mov    eax,ds:0x840d3f0
 806014f:	8b 15 18 d4 40 08    	mov    edx,DWORD PTR ds:0x840d418
 8060155:	a3 34 d4 40 08       	mov    ds:0x840d434,eax
 806015a:	8b 04 95 30 d4 40 08 	mov    eax,DWORD PTR [edx*4+0x840d430]
 8060161:	8b 15 d0 d3 20 08    	mov    edx,DWORD PTR ds:0x820d3d0
 8060167:	89 10                	mov    DWORD PTR [eax],edx
 8060169:	b8 47 e7 04 88       	mov    eax,0x8804e747
 806016e:	a3 c0 d3 20 08       	mov    ds:0x820d3c0,eax
 8060173:	a1 18 d4 40 08       	mov    eax,ds:0x840d418
 8060178:	8b 04 85 20 d4 40 08 	mov    eax,DWORD PTR [eax*4+0x840d420]
 806017f:	8b 15 c0 d3 20 08    	mov    edx,DWORD PTR ds:0x820d3c0
 8060185:	89 10                	mov    DWORD PTR [eax],edx
 8060187:	8b 0d 18 d4 40 08    	mov    ecx,DWORD PTR ds:0x840d418
 806018d:	c7 05 34 d4 40 08 50 	mov    DWORD PTR ds:0x840d434,0x860d450
 8060194:	d4 60 08 
 8060197:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 806019e:	8b 15 00 43 06 08    	mov    edx,DWORD PTR ds:0x8064300
 80601a4:	89 10                	mov    DWORD PTR [eax],edx
 80601a6:	8b 15 04 43 06 08    	mov    edx,DWORD PTR ds:0x8064304
 80601ac:	89 50 04             	mov    DWORD PTR [eax+0x4],edx
 80601af:	8b 15 08 43 06 08    	mov    edx,DWORD PTR ds:0x8064308
 80601b5:	89 50 08             	mov    DWORD PTR [eax+0x8],edx
 80601b8:	8b 15 0c 43 06 08    	mov    edx,DWORD PTR ds:0x806430c
 80601be:	89 50 0c             	mov    DWORD PTR [eax+0xc],edx
 80601c1:	c7 05 34 d4 40 08 60 	mov    DWORD PTR ds:0x840d434,0x860d460
 80601c8:	d4 60 08 
 80601cb:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 80601d2:	8b 15 10 43 06 08    	mov    edx,DWORD PTR ds:0x8064310
 80601d8:	89 10                	mov    DWORD PTR [eax],edx
 80601da:	8b 15 14 43 06 08    	mov    edx,DWORD PTR ds:0x8064314
 80601e0:	89 50 04             	mov    DWORD PTR [eax+0x4],edx
 80601e3:	8b 15 18 43 06 08    	mov    edx,DWORD PTR ds:0x8064318
 80601e9:	89 50 08             	mov    DWORD PTR [eax+0x8],edx
 80601ec:	c7 05 34 d4 40 08 6c 	mov    DWORD PTR ds:0x840d434,0x860d46c
 80601f3:	d4 60 08 
 80601f6:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 80601fd:	8b 15 20 43 06 08    	mov    edx,DWORD PTR ds:0x8064320
 8060203:	89 10                	mov    DWORD PTR [eax],edx
 8060205:	8b 15 24 43 06 08    	mov    edx,DWORD PTR ds:0x8064324
 806020b:	89 50 04             	mov    DWORD PTR [eax+0x4],edx
 806020e:	8b 15 28 43 06 08    	mov    edx,DWORD PTR ds:0x8064328
 8060214:	89 50 08             	mov    DWORD PTR [eax+0x8],edx
 8060217:	8b 15 2c 43 06 08    	mov    edx,DWORD PTR ds:0x806432c
 806021d:	89 50 0c             	mov    DWORD PTR [eax+0xc],edx
 8060220:	8b 15 30 43 06 08    	mov    edx,DWORD PTR ds:0x8064330
 8060226:	89 50 10             	mov    DWORD PTR [eax+0x10],edx
 8060229:	8b 15 34 43 06 08    	mov    edx,DWORD PTR ds:0x8064334
 806022f:	89 50 14             	mov    DWORD PTR [eax+0x14],edx
 8060232:	a1 18 d4 40 08       	mov    eax,ds:0x840d418
 8060237:	8b 04 85 10 d4 40 08 	mov    eax,DWORD PTR [eax*4+0x840d410]
 806023e:	c7 00 00 00 00 00    	mov    DWORD PTR [eax],0x0
 8060244:	a1 28 d4 40 08       	mov    eax,ds:0x840d428
 8060249:	ba 44 02 06 88       	mov    edx,0x88060244
 806024e:	a3 b0 d2 20 08       	mov    ds:0x820d2b0,eax
 8060253:	89 15 b4 d2 20 08    	mov    DWORD PTR ds:0x820d2b4,edx
 8060259:	b8 00 00 00 00       	mov    eax,0x0
 806025e:	b9 00 00 00 00       	mov    ecx,0x0
 8060263:	ba 00 00 00 00       	mov    edx,0x0
 8060268:	a0 b0 d2 20 08       	mov    al,ds:0x820d2b0
 806026d:	8b 0c 85 c0 78 06 08 	mov    ecx,DWORD PTR [eax*4+0x80678c0]
 8060274:	8a 15 b4 d2 20 08    	mov    dl,BYTE PTR ds:0x820d2b4
 806027a:	8a 14 11             	mov    dl,BYTE PTR [ecx+edx*1]
 806027d:	89 15 a0 d2 20 08    	mov    DWORD PTR ds:0x820d2a0,edx
 8060283:	a0 b1 d2 20 08       	mov    al,ds:0x820d2b1
 8060288:	8b 0c 85 c0 78 06 08 	mov    ecx,DWORD PTR [eax*4+0x80678c0]
 806028f:	8a 15 b5 d2 20 08    	mov    dl,BYTE PTR ds:0x820d2b5
 8060295:	8a 14 11             	mov    dl,BYTE PTR [ecx+edx*1]
 8060298:	89 15 a4 d2 20 08    	mov    DWORD PTR ds:0x820d2a4,edx
 806029e:	a0 b2 d2 20 08       	mov    al,ds:0x820d2b2
 80602a3:	8b 0c 85 c0 78 06 08 	mov    ecx,DWORD PTR [eax*4+0x80678c0]
 80602aa:	8a 15 b6 d2 20 08    	mov    dl,BYTE PTR ds:0x820d2b6
 80602b0:	8a 14 11             	mov    dl,BYTE PTR [ecx+edx*1]
 80602b3:	89 15 a8 d2 20 08    	mov    DWORD PTR ds:0x820d2a8,edx
 80602b9:	a0 b3 d2 20 08       	mov    al,ds:0x820d2b3
 80602be:	8b 0c 85 c0 78 06 08 	mov    ecx,DWORD PTR [eax*4+0x80678c0]
 80602c5:	8a 15 b7 d2 20 08    	mov    dl,BYTE PTR ds:0x820d2b7
 80602cb:	8a 14 11             	mov    dl,BYTE PTR [ecx+edx*1]
 80602ce:	89 15 ac d2 20 08    	mov    DWORD PTR ds:0x820d2ac,edx
 80602d4:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 80602d9:	8b 15 a4 d2 20 08    	mov    edx,DWORD PTR ds:0x820d2a4
 80602df:	8b 04 85 60 43 06 08 	mov    eax,DWORD PTR [eax*4+0x8064360]
 80602e6:	8b 04 90             	mov    eax,DWORD PTR [eax+edx*4]
 80602e9:	a3 a0 d2 20 08       	mov    ds:0x820d2a0,eax
 80602ee:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 80602f3:	8b 15 a8 d2 20 08    	mov    edx,DWORD PTR ds:0x820d2a8
 80602f9:	8b 04 85 60 43 06 08 	mov    eax,DWORD PTR [eax*4+0x8064360]
 8060300:	8b 04 90             	mov    eax,DWORD PTR [eax+edx*4]
 8060303:	a3 a0 d2 20 08       	mov    ds:0x820d2a0,eax
 8060308:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 806030d:	8b 15 ac d2 20 08    	mov    edx,DWORD PTR ds:0x820d2ac
 8060313:	8b 04 85 60 43 06 08 	mov    eax,DWORD PTR [eax*4+0x8064360]
 806031a:	8b 04 90             	mov    eax,DWORD PTR [eax+edx*4]
 806031d:	a3 a0 d2 20 08       	mov    ds:0x820d2a0,eax
 8060322:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 8060327:	a3 a0 d2 20 08       	mov    ds:0x820d2a0,eax
 806032c:	8b 0d a0 d2 20 08    	mov    ecx,DWORD PTR ds:0x820d2a0
 8060332:	c7 05 34 d4 40 08 00 	mov    DWORD PTR ds:0x840d434,0x8064300
 8060339:	43 06 08 
 806033c:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 8060343:	8b 15 50 d4 60 08    	mov    edx,DWORD PTR ds:0x860d450
 8060349:	89 10                	mov    DWORD PTR [eax],edx
 806034b:	c7 05 34 d4 40 08 04 	mov    DWORD PTR ds:0x840d434,0x8064304
 8060352:	43 06 08 
 8060355:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 806035c:	8b 15 54 d4 60 08    	mov    edx,DWORD PTR ds:0x860d454
 8060362:	89 10                	mov    DWORD PTR [eax],edx
 8060364:	c7 05 34 d4 40 08 08 	mov    DWORD PTR ds:0x840d434,0x8064308
 806036b:	43 06 08 
 806036e:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 8060375:	8b 15 58 d4 60 08    	mov    edx,DWORD PTR ds:0x860d458
 806037b:	89 10                	mov    DWORD PTR [eax],edx
 806037d:	c7 05 34 d4 40 08 0c 	mov    DWORD PTR ds:0x840d434,0x806430c
 8060384:	43 06 08 
 8060387:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 806038e:	8b 15 5c d4 60 08    	mov    edx,DWORD PTR ds:0x860d45c
 8060394:	89 10                	mov    DWORD PTR [eax],edx
 8060396:	c7 05 34 d4 40 08 10 	mov    DWORD PTR ds:0x840d434,0x8064310
 806039d:	43 06 08 
 80603a0:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 80603a7:	8b 15 60 d4 60 08    	mov    edx,DWORD PTR ds:0x860d460
 80603ad:	89 10                	mov    DWORD PTR [eax],edx
 80603af:	c7 05 34 d4 40 08 14 	mov    DWORD PTR ds:0x840d434,0x8064314
 80603b6:	43 06 08 
 80603b9:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 80603c0:	8b 15 64 d4 60 08    	mov    edx,DWORD PTR ds:0x860d464
 80603c6:	89 10                	mov    DWORD PTR [eax],edx
 80603c8:	c7 05 34 d4 40 08 18 	mov    DWORD PTR ds:0x840d434,0x8064318
 80603cf:	43 06 08 
 80603d2:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 80603d9:	8b 15 68 d4 60 08    	mov    edx,DWORD PTR ds:0x860d468
 80603df:	89 10                	mov    DWORD PTR [eax],edx
 80603e1:	c7 05 34 d4 40 08 20 	mov    DWORD PTR ds:0x840d434,0x8064320
 80603e8:	43 06 08 
 80603eb:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 80603f2:	8b 15 6c d4 60 08    	mov    edx,DWORD PTR ds:0x860d46c
 80603f8:	89 10                	mov    DWORD PTR [eax],edx
 80603fa:	8b 15 70 d4 60 08    	mov    edx,DWORD PTR ds:0x860d470
 8060400:	89 50 04             	mov    DWORD PTR [eax+0x4],edx
 8060403:	c7 05 34 d4 40 08 28 	mov    DWORD PTR ds:0x840d434,0x8064328
 806040a:	43 06 08 
 806040d:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 8060414:	8b 15 74 d4 60 08    	mov    edx,DWORD PTR ds:0x860d474
 806041a:	89 10                	mov    DWORD PTR [eax],edx
 806041c:	8b 15 78 d4 60 08    	mov    edx,DWORD PTR ds:0x860d478
 8060422:	89 50 04             	mov    DWORD PTR [eax+0x4],edx
 8060425:	c7 05 34 d4 40 08 30 	mov    DWORD PTR ds:0x840d434,0x8064330
 806042c:	43 06 08 
 806042f:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 8060436:	8b 15 7c d4 60 08    	mov    edx,DWORD PTR ds:0x860d47c
 806043c:	89 10                	mov    DWORD PTR [eax],edx
 806043e:	8b 15 80 d4 60 08    	mov    edx,DWORD PTR ds:0x860d480
 8060444:	89 50 04             	mov    DWORD PTR [eax+0x4],edx
 8060447:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 806044c:	8b 04 85 10 d4 40 08 	mov    eax,DWORD PTR [eax*4+0x840d410]
 8060453:	c7 00 01 00 00 00    	mov    DWORD PTR [eax],0x1
 8060459:	a1 f0 d3 40 08       	mov    eax,ds:0x840d3f0
 806045e:	8b 80 a0 ff df ff    	mov    eax,DWORD PTR [eax-0x200060]
 8060464:	8b 80 a0 ff df ff    	mov    eax,DWORD PTR [eax-0x200060]
 806046a:	8b 80 a0 ff df ff    	mov    eax,DWORD PTR [eax-0x200060]
 8060470:	a3 d0 d3 20 08       	mov    ds:0x820d3d0,eax
 8060475:	b8 f0 d3 40 08       	mov    eax,0x840d3f0
 806047a:	8b 15 18 d4 40 08    	mov    edx,DWORD PTR ds:0x840d418
 8060480:	a3 34 d4 40 08       	mov    ds:0x840d434,eax
 8060485:	8b 04 95 30 d4 40 08 	mov    eax,DWORD PTR [edx*4+0x840d430]
 806048c:	8b 15 d0 d3 20 08    	mov    edx,DWORD PTR ds:0x820d3d0
 8060492:	89 10                	mov    DWORD PTR [eax],edx
 8060494:	c7 05 0c 43 06 08 01 	mov    DWORD PTR ds:0x806430c,0x1
 806049b:	00 00 00 
 806049e:	a1 f4 d3 40 08       	mov    eax,ds:0x840d3f4
 80604a3:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 80604a9:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 80604af:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 80604b5:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 80604bb:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 80604c1:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 80604c7:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 80604cd:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 80604d3:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 80604d9:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 80604df:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 80604e5:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 80604eb:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 80604f1:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 80604f7:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 80604fd:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060503:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060509:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 806050f:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060515:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 806051b:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060521:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060527:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 806052d:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060533:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060539:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 806053f:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060545:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 806054b:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060551:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060557:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 806055d:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060563:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060569:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 806056f:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060575:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 806057b:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060581:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060587:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 806058d:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060593:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060599:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 806059f:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 80605a5:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 80605ab:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 80605b1:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 80605b7:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 80605bd:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 80605c3:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 80605c9:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 80605cf:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 80605d5:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 80605db:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 80605e1:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 80605e7:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 80605ed:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 80605f3:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 80605f9:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 80605ff:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060605:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 806060b:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060611:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060617:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 806061d:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060623:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060629:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 806062f:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060635:	8b 15 18 d4 40 08    	mov    edx,DWORD PTR ds:0x840d418
 806063b:	a3 34 d4 40 08       	mov    ds:0x840d434,eax
 8060640:	8b 04 95 30 d4 40 08 	mov    eax,DWORD PTR [edx*4+0x840d430]
 8060647:	8b 15 0c 43 06 08    	mov    edx,DWORD PTR ds:0x806430c
 806064d:	89 10                	mov    DWORD PTR [eax],edx
 806064f:	c7 05 0c 43 06 08 00 	mov    DWORD PTR ds:0x806430c,0x0
 8060656:	00 00 00 
 8060659:	a1 f4 d3 40 08       	mov    eax,ds:0x840d3f4
 806065e:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060664:	8b 15 18 d4 40 08    	mov    edx,DWORD PTR ds:0x840d418
 806066a:	a3 34 d4 40 08       	mov    ds:0x840d434,eax
 806066f:	8b 04 95 30 d4 40 08 	mov    eax,DWORD PTR [edx*4+0x840d430]
 8060676:	8b 15 0c 43 06 08    	mov    edx,DWORD PTR ds:0x806430c
 806067c:	89 10                	mov    DWORD PTR [eax],edx
 806067e:	a1 28 d4 40 08       	mov    eax,ds:0x840d428
 8060683:	ba 7e 06 06 88       	mov    edx,0x8806067e
 8060688:	a3 b0 d2 20 08       	mov    ds:0x820d2b0,eax
 806068d:	89 15 b4 d2 20 08    	mov    DWORD PTR ds:0x820d2b4,edx
 8060693:	b8 00 00 00 00       	mov    eax,0x0
 8060698:	b9 00 00 00 00       	mov    ecx,0x0
 806069d:	ba 00 00 00 00       	mov    edx,0x0
 80606a2:	a0 b0 d2 20 08       	mov    al,ds:0x820d2b0
 80606a7:	8b 0c 85 c0 78 06 08 	mov    ecx,DWORD PTR [eax*4+0x80678c0]
 80606ae:	8a 15 b4 d2 20 08    	mov    dl,BYTE PTR ds:0x820d2b4
 80606b4:	8a 14 11             	mov    dl,BYTE PTR [ecx+edx*1]
 80606b7:	89 15 a0 d2 20 08    	mov    DWORD PTR ds:0x820d2a0,edx
 80606bd:	a0 b1 d2 20 08       	mov    al,ds:0x820d2b1
 80606c2:	8b 0c 85 c0 78 06 08 	mov    ecx,DWORD PTR [eax*4+0x80678c0]
 80606c9:	8a 15 b5 d2 20 08    	mov    dl,BYTE PTR ds:0x820d2b5
 80606cf:	8a 14 11             	mov    dl,BYTE PTR [ecx+edx*1]
 80606d2:	89 15 a4 d2 20 08    	mov    DWORD PTR ds:0x820d2a4,edx
 80606d8:	a0 b2 d2 20 08       	mov    al,ds:0x820d2b2
 80606dd:	8b 0c 85 c0 78 06 08 	mov    ecx,DWORD PTR [eax*4+0x80678c0]
 80606e4:	8a 15 b6 d2 20 08    	mov    dl,BYTE PTR ds:0x820d2b6
 80606ea:	8a 14 11             	mov    dl,BYTE PTR [ecx+edx*1]
 80606ed:	89 15 a8 d2 20 08    	mov    DWORD PTR ds:0x820d2a8,edx
 80606f3:	a0 b3 d2 20 08       	mov    al,ds:0x820d2b3
 80606f8:	8b 0c 85 c0 78 06 08 	mov    ecx,DWORD PTR [eax*4+0x80678c0]
 80606ff:	8a 15 b7 d2 20 08    	mov    dl,BYTE PTR ds:0x820d2b7
 8060705:	8a 14 11             	mov    dl,BYTE PTR [ecx+edx*1]
 8060708:	89 15 ac d2 20 08    	mov    DWORD PTR ds:0x820d2ac,edx
 806070e:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 8060713:	8b 15 a4 d2 20 08    	mov    edx,DWORD PTR ds:0x820d2a4
 8060719:	8b 04 85 60 43 06 08 	mov    eax,DWORD PTR [eax*4+0x8064360]
 8060720:	8b 04 90             	mov    eax,DWORD PTR [eax+edx*4]
 8060723:	a3 a0 d2 20 08       	mov    ds:0x820d2a0,eax
 8060728:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 806072d:	8b 15 a8 d2 20 08    	mov    edx,DWORD PTR ds:0x820d2a8
 8060733:	8b 04 85 60 43 06 08 	mov    eax,DWORD PTR [eax*4+0x8064360]
 806073a:	8b 04 90             	mov    eax,DWORD PTR [eax+edx*4]
 806073d:	a3 a0 d2 20 08       	mov    ds:0x820d2a0,eax
 8060742:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 8060747:	8b 15 ac d2 20 08    	mov    edx,DWORD PTR ds:0x820d2ac
 806074d:	8b 04 85 60 43 06 08 	mov    eax,DWORD PTR [eax*4+0x8064360]
 8060754:	8b 04 90             	mov    eax,DWORD PTR [eax+edx*4]
 8060757:	a3 a0 d2 20 08       	mov    ds:0x820d2a0,eax
 806075c:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 8060761:	a3 a0 d2 20 08       	mov    ds:0x820d2a0,eax
 8060766:	8b 0d a0 d2 20 08    	mov    ecx,DWORD PTR ds:0x820d2a0
 806076c:	c7 05 34 d4 40 08 00 	mov    DWORD PTR ds:0x840d434,0x8064300
 8060773:	43 06 08 
 8060776:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 806077d:	8b 15 50 d4 60 08    	mov    edx,DWORD PTR ds:0x860d450
 8060783:	89 10                	mov    DWORD PTR [eax],edx
 8060785:	c7 05 34 d4 40 08 04 	mov    DWORD PTR ds:0x840d434,0x8064304
 806078c:	43 06 08 
 806078f:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 8060796:	8b 15 54 d4 60 08    	mov    edx,DWORD PTR ds:0x860d454
 806079c:	89 10                	mov    DWORD PTR [eax],edx
 806079e:	c7 05 34 d4 40 08 08 	mov    DWORD PTR ds:0x840d434,0x8064308
 80607a5:	43 06 08 
 80607a8:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 80607af:	8b 15 58 d4 60 08    	mov    edx,DWORD PTR ds:0x860d458
 80607b5:	89 10                	mov    DWORD PTR [eax],edx
 80607b7:	c7 05 34 d4 40 08 0c 	mov    DWORD PTR ds:0x840d434,0x806430c
 80607be:	43 06 08 
 80607c1:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 80607c8:	8b 15 5c d4 60 08    	mov    edx,DWORD PTR ds:0x860d45c
 80607ce:	89 10                	mov    DWORD PTR [eax],edx
 80607d0:	c7 05 34 d4 40 08 10 	mov    DWORD PTR ds:0x840d434,0x8064310
 80607d7:	43 06 08 
 80607da:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 80607e1:	8b 15 60 d4 60 08    	mov    edx,DWORD PTR ds:0x860d460
 80607e7:	89 10                	mov    DWORD PTR [eax],edx
 80607e9:	c7 05 34 d4 40 08 14 	mov    DWORD PTR ds:0x840d434,0x8064314
 80607f0:	43 06 08 
 80607f3:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 80607fa:	8b 15 64 d4 60 08    	mov    edx,DWORD PTR ds:0x860d464
 8060800:	89 10                	mov    DWORD PTR [eax],edx
 8060802:	c7 05 34 d4 40 08 18 	mov    DWORD PTR ds:0x840d434,0x8064318
 8060809:	43 06 08 
 806080c:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 8060813:	8b 15 68 d4 60 08    	mov    edx,DWORD PTR ds:0x860d468
 8060819:	89 10                	mov    DWORD PTR [eax],edx
 806081b:	c7 05 34 d4 40 08 20 	mov    DWORD PTR ds:0x840d434,0x8064320
 8060822:	43 06 08 
 8060825:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 806082c:	8b 15 6c d4 60 08    	mov    edx,DWORD PTR ds:0x860d46c
 8060832:	89 10                	mov    DWORD PTR [eax],edx
 8060834:	8b 15 70 d4 60 08    	mov    edx,DWORD PTR ds:0x860d470
 806083a:	89 50 04             	mov    DWORD PTR [eax+0x4],edx
 806083d:	c7 05 34 d4 40 08 28 	mov    DWORD PTR ds:0x840d434,0x8064328
 8060844:	43 06 08 
 8060847:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 806084e:	8b 15 74 d4 60 08    	mov    edx,DWORD PTR ds:0x860d474
 8060854:	89 10                	mov    DWORD PTR [eax],edx
 8060856:	8b 15 78 d4 60 08    	mov    edx,DWORD PTR ds:0x860d478
 806085c:	89 50 04             	mov    DWORD PTR [eax+0x4],edx
 806085f:	c7 05 34 d4 40 08 30 	mov    DWORD PTR ds:0x840d434,0x8064330
 8060866:	43 06 08 
 8060869:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 8060870:	8b 15 7c d4 60 08    	mov    edx,DWORD PTR ds:0x860d47c
 8060876:	89 10                	mov    DWORD PTR [eax],edx
 8060878:	8b 15 80 d4 60 08    	mov    edx,DWORD PTR ds:0x860d480
 806087e:	89 50 04             	mov    DWORD PTR [eax+0x4],edx
 8060881:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 8060886:	8b 04 85 10 d4 40 08 	mov    eax,DWORD PTR [eax*4+0x840d410]
 806088d:	c7 00 01 00 00 00    	mov    DWORD PTR [eax],0x1
 8060893:	a1 f4 d3 40 08       	mov    eax,ds:0x840d3f4
 8060898:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 806089e:	a3 0c 43 06 08       	mov    ds:0x806430c,eax
 80608a3:	a1 0c 43 06 08       	mov    eax,ds:0x806430c
 80608a8:	8b 15 18 d4 40 08    	mov    edx,DWORD PTR ds:0x840d418
 80608ae:	a3 34 d4 40 08       	mov    ds:0x840d434,eax
 80608b3:	8b 04 95 30 d4 40 08 	mov    eax,DWORD PTR [edx*4+0x840d430]
 80608ba:	8b 00                	mov    eax,DWORD PTR [eax]
 80608bc:	a3 0c 43 06 08       	mov    ds:0x806430c,eax
 80608c1:	a1 f4 d3 40 08       	mov    eax,ds:0x840d3f4
 80608c6:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 80608cc:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 80608d2:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 80608d8:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 80608de:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 80608e4:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 80608ea:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 80608f0:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 80608f6:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 80608fc:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060902:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060908:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 806090e:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060914:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 806091a:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060920:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060926:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 806092c:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060932:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060938:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 806093e:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060944:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 806094a:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060950:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060956:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 806095c:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060962:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060968:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 806096e:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060974:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 806097a:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060980:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060986:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 806098c:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060992:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060998:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 806099e:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 80609a4:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 80609aa:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 80609b0:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 80609b6:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 80609bc:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 80609c2:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 80609c8:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 80609ce:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 80609d4:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 80609da:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 80609e0:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 80609e6:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 80609ec:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 80609f2:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 80609f8:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 80609fe:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060a04:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060a0a:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060a10:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060a16:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060a1c:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060a22:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060a28:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060a2e:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060a34:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060a3a:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060a40:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060a46:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060a4c:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060a52:	a3 08 43 06 08       	mov    ds:0x8064308,eax
 8060a57:	a1 0c 43 06 08       	mov    eax,ds:0x806430c
 8060a5c:	8b 15 08 43 06 08    	mov    edx,DWORD PTR ds:0x8064308
 8060a62:	a3 b0 d2 20 08       	mov    ds:0x820d2b0,eax
 8060a67:	89 15 b4 d2 20 08    	mov    DWORD PTR ds:0x820d2b4,edx
 8060a6d:	b8 00 00 00 00       	mov    eax,0x0
 8060a72:	b9 00 00 00 00       	mov    ecx,0x0
 8060a77:	c7 05 c0 d2 20 08 00 	mov    DWORD PTR ds:0x820d2c0,0x0
 8060a7e:	00 00 00 
 8060a81:	66 a1 b0 d2 20 08    	mov    ax,ds:0x820d2b0
 8060a87:	66 8b 0d b4 d2 20 08 	mov    cx,WORD PTR ds:0x820d2b4
 8060a8e:	8b 14 85 f0 81 07 08 	mov    edx,DWORD PTR [eax*4+0x80781f0]
 8060a95:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 8060a98:	66 8b 0d c2 d2 20 08 	mov    cx,WORD PTR ds:0x820d2c2
 8060a9f:	8b 14 95 f0 81 07 08 	mov    edx,DWORD PTR [edx*4+0x80781f0]
 8060aa6:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 8060aa9:	66 89 15 b8 d2 20 08 	mov    WORD PTR ds:0x820d2b8,dx
 8060ab0:	89 15 c0 d2 20 08    	mov    DWORD PTR ds:0x820d2c0,edx
 8060ab6:	66 a1 b2 d2 20 08    	mov    ax,ds:0x820d2b2
 8060abc:	66 8b 0d b6 d2 20 08 	mov    cx,WORD PTR ds:0x820d2b6
 8060ac3:	8b 14 85 f0 81 07 08 	mov    edx,DWORD PTR [eax*4+0x80781f0]
 8060aca:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 8060acd:	66 8b 0d c2 d2 20 08 	mov    cx,WORD PTR ds:0x820d2c2
 8060ad4:	8b 14 95 f0 81 07 08 	mov    edx,DWORD PTR [edx*4+0x80781f0]
 8060adb:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 8060ade:	66 89 15 ba d2 20 08 	mov    WORD PTR ds:0x820d2ba,dx
 8060ae5:	89 15 c0 d2 20 08    	mov    DWORD PTR ds:0x820d2c0,edx
 8060aeb:	a1 b8 d2 20 08       	mov    eax,ds:0x820d2b8
 8060af0:	a3 08 43 06 08       	mov    ds:0x8064308,eax
 8060af5:	a1 08 43 06 08       	mov    eax,ds:0x8064308
 8060afa:	8b 15 18 d4 40 08    	mov    edx,DWORD PTR ds:0x840d418
 8060b00:	a3 34 d4 40 08       	mov    ds:0x840d434,eax
 8060b05:	8b 04 95 30 d4 40 08 	mov    eax,DWORD PTR [edx*4+0x840d430]
 8060b0c:	ba 00 00 00 00       	mov    edx,0x0
 8060b11:	8a 10                	mov    dl,BYTE PTR [eax]
 8060b13:	89 15 00 43 06 08    	mov    DWORD PTR ds:0x8064300,edx
 8060b19:	ba 00 00 00 00       	mov    edx,0x0
 8060b1e:	8a 15 00 43 06 08    	mov    dl,BYTE PTR ds:0x8064300
 8060b24:	89 15 08 43 06 08    	mov    DWORD PTR ds:0x8064308,edx
 8060b2a:	b8 98 41 06 08       	mov    eax,0x8064198
 8060b2f:	a3 04 43 06 08       	mov    ds:0x8064304,eax
 8060b34:	a1 0c 43 06 08       	mov    eax,ds:0x806430c
 8060b39:	8b 15 04 43 06 08    	mov    edx,DWORD PTR ds:0x8064304
 8060b3f:	a3 b0 d2 20 08       	mov    ds:0x820d2b0,eax
 8060b44:	89 15 b4 d2 20 08    	mov    DWORD PTR ds:0x820d2b4,edx
 8060b4a:	b8 00 00 00 00       	mov    eax,0x0
 8060b4f:	b9 00 00 00 00       	mov    ecx,0x0
 8060b54:	c7 05 c0 d2 20 08 00 	mov    DWORD PTR ds:0x820d2c0,0x0
 8060b5b:	00 00 00 
 8060b5e:	66 a1 b0 d2 20 08    	mov    ax,ds:0x820d2b0
 8060b64:	66 8b 0d b4 d2 20 08 	mov    cx,WORD PTR ds:0x820d2b4
 8060b6b:	8b 14 85 f0 81 07 08 	mov    edx,DWORD PTR [eax*4+0x80781f0]
 8060b72:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 8060b75:	66 8b 0d c2 d2 20 08 	mov    cx,WORD PTR ds:0x820d2c2
 8060b7c:	8b 14 95 f0 81 07 08 	mov    edx,DWORD PTR [edx*4+0x80781f0]
 8060b83:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 8060b86:	66 89 15 b8 d2 20 08 	mov    WORD PTR ds:0x820d2b8,dx
 8060b8d:	89 15 c0 d2 20 08    	mov    DWORD PTR ds:0x820d2c0,edx
 8060b93:	66 a1 b2 d2 20 08    	mov    ax,ds:0x820d2b2
 8060b99:	66 8b 0d b6 d2 20 08 	mov    cx,WORD PTR ds:0x820d2b6
 8060ba0:	8b 14 85 f0 81 07 08 	mov    edx,DWORD PTR [eax*4+0x80781f0]
 8060ba7:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 8060baa:	66 8b 0d c2 d2 20 08 	mov    cx,WORD PTR ds:0x820d2c2
 8060bb1:	8b 14 95 f0 81 07 08 	mov    edx,DWORD PTR [edx*4+0x80781f0]
 8060bb8:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 8060bbb:	66 89 15 ba d2 20 08 	mov    WORD PTR ds:0x820d2ba,dx
 8060bc2:	89 15 c0 d2 20 08    	mov    DWORD PTR ds:0x820d2c0,edx
 8060bc8:	a1 b8 d2 20 08       	mov    eax,ds:0x820d2b8
 8060bcd:	a3 0c 43 06 08       	mov    ds:0x806430c,eax
 8060bd2:	a1 0c 43 06 08       	mov    eax,ds:0x806430c
 8060bd7:	8b 15 18 d4 40 08    	mov    edx,DWORD PTR ds:0x840d418
 8060bdd:	a3 34 d4 40 08       	mov    ds:0x840d434,eax
 8060be2:	8b 04 95 30 d4 40 08 	mov    eax,DWORD PTR [edx*4+0x840d430]
 8060be9:	ba 00 00 00 00       	mov    edx,0x0
 8060bee:	8a 10                	mov    dl,BYTE PTR [eax]
 8060bf0:	89 15 00 43 06 08    	mov    DWORD PTR ds:0x8064300,edx
 8060bf6:	ba 00 00 00 00       	mov    edx,0x0
 8060bfb:	8a 15 00 43 06 08    	mov    dl,BYTE PTR ds:0x8064300
 8060c01:	89 15 0c 43 06 08    	mov    DWORD PTR ds:0x806430c,edx
 8060c07:	a1 08 43 06 08       	mov    eax,ds:0x8064308
 8060c0c:	8b 15 0c 43 06 08    	mov    edx,DWORD PTR ds:0x806430c
 8060c12:	b9 13 10 06 88       	mov    ecx,0x88061013
 8060c17:	89 0d c0 d3 20 08    	mov    DWORD PTR ds:0x820d3c0,ecx
 8060c1d:	a3 b0 d2 20 08       	mov    ds:0x820d2b0,eax
 8060c22:	89 15 b4 d2 20 08    	mov    DWORD PTR ds:0x820d2b4,edx
 8060c28:	89 15 50 d3 20 08    	mov    DWORD PTR ds:0x820d350,edx
 8060c2e:	b8 00 00 00 00       	mov    eax,0x0
 8060c33:	b9 00 00 00 00       	mov    ecx,0x0
 8060c38:	c7 05 c0 d2 20 08 01 	mov    DWORD PTR ds:0x820d2c0,0x1
 8060c3f:	00 00 00 
 8060c42:	66 a1 b0 d2 20 08    	mov    ax,ds:0x820d2b0
 8060c48:	66 8b 0d b4 d2 20 08 	mov    cx,WORD PTR ds:0x820d2b4
 8060c4f:	66 8b 0c 4d 10 83 17 	mov    cx,WORD PTR [ecx*2+0x8178310]
 8060c56:	08 
 8060c57:	8b 14 85 f0 81 07 08 	mov    edx,DWORD PTR [eax*4+0x80781f0]
 8060c5e:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 8060c61:	8b 14 95 f0 81 07 08 	mov    edx,DWORD PTR [edx*4+0x80781f0]
 8060c68:	8b 0d c0 d2 20 08    	mov    ecx,DWORD PTR ds:0x820d2c0
 8060c6e:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 8060c71:	66 89 15 b8 d2 20 08 	mov    WORD PTR ds:0x820d2b8,dx
 8060c78:	89 15 be d2 20 08    	mov    DWORD PTR ds:0x820d2be,edx
 8060c7e:	66 a1 b2 d2 20 08    	mov    ax,ds:0x820d2b2
 8060c84:	66 8b 0d b6 d2 20 08 	mov    cx,WORD PTR ds:0x820d2b6
 8060c8b:	66 8b 0c 4d 10 83 17 	mov    cx,WORD PTR [ecx*2+0x8178310]
 8060c92:	08 
 8060c93:	8b 14 85 f0 81 07 08 	mov    edx,DWORD PTR [eax*4+0x80781f0]
 8060c9a:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 8060c9d:	8b 14 95 f0 81 07 08 	mov    edx,DWORD PTR [edx*4+0x80781f0]
 8060ca4:	8b 0d c0 d2 20 08    	mov    ecx,DWORD PTR ds:0x820d2c0
 8060caa:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 8060cad:	66 89 15 ba d2 20 08 	mov    WORD PTR ds:0x820d2ba,dx
 8060cb4:	89 15 be d2 20 08    	mov    DWORD PTR ds:0x820d2be,edx
 8060cba:	a1 50 d3 20 08       	mov    eax,ds:0x820d350
 8060cbf:	a3 b4 d2 20 08       	mov    ds:0x820d2b4,eax
 8060cc4:	b8 00 00 00 00       	mov    eax,0x0
 8060cc9:	a0 c0 d2 20 08       	mov    al,ds:0x820d2c0
 8060cce:	8a 80 d0 45 06 08    	mov    al,BYTE PTR [eax+0x80645d0]
 8060cd4:	a2 bc d3 20 08       	mov    ds:0x820d3bc,al
 8060cd9:	a0 bb d2 20 08       	mov    al,ds:0x820d2bb
 8060cde:	8b 04 85 50 64 06 08 	mov    eax,DWORD PTR [eax*4+0x8066450]
 8060ce5:	a2 b4 d3 20 08       	mov    ds:0x820d3b4,al
 8060cea:	b8 00 00 00 00       	mov    eax,0x0
 8060cef:	ba 00 00 00 00       	mov    edx,0x0
 8060cf4:	8a 15 b8 d2 20 08    	mov    dl,BYTE PTR ds:0x820d2b8
 8060cfa:	8a 84 02 c0 43 06 08 	mov    al,BYTE PTR [edx+eax*1+0x80643c0]
 8060d01:	8a 15 b9 d2 20 08    	mov    dl,BYTE PTR ds:0x820d2b9
 8060d07:	8a 84 02 c0 43 06 08 	mov    al,BYTE PTR [edx+eax*1+0x80643c0]
 8060d0e:	8a 15 ba d2 20 08    	mov    dl,BYTE PTR ds:0x820d2ba
 8060d14:	8a 84 02 c0 43 06 08 	mov    al,BYTE PTR [edx+eax*1+0x80643c0]
 8060d1b:	8a 15 bb d2 20 08    	mov    dl,BYTE PTR ds:0x820d2bb
 8060d21:	8a 84 02 c0 43 06 08 	mov    al,BYTE PTR [edx+eax*1+0x80643c0]
 8060d28:	8a 80 d0 45 06 08    	mov    al,BYTE PTR [eax+0x80645d0]
 8060d2e:	a2 b0 d3 20 08       	mov    ds:0x820d3b0,al
 8060d33:	ba 40 d2 20 08       	mov    edx,0x820d240
 8060d38:	a0 b3 d2 20 08       	mov    al,ds:0x820d2b3
 8060d3d:	8b 04 85 50 64 06 08 	mov    eax,DWORD PTR [eax*4+0x8066450]
 8060d44:	8b 14 82             	mov    edx,DWORD PTR [edx+eax*4]
 8060d47:	a0 b7 d2 20 08       	mov    al,ds:0x820d2b7
 8060d4c:	8b 04 85 50 64 06 08 	mov    eax,DWORD PTR [eax*4+0x8066450]
 8060d53:	8b 14 82             	mov    edx,DWORD PTR [edx+eax*4]
 8060d56:	a0 bb d2 20 08       	mov    al,ds:0x820d2bb
 8060d5b:	8b 04 85 50 64 06 08 	mov    eax,DWORD PTR [eax*4+0x8066450]
 8060d62:	8b 14 82             	mov    edx,DWORD PTR [edx+eax*4]
 8060d65:	8b 12                	mov    edx,DWORD PTR [edx]
 8060d67:	88 15 b8 d3 20 08    	mov    BYTE PTR ds:0x820d3b8,dl
 8060d6d:	a1 b0 d3 20 08       	mov    eax,ds:0x820d3b0
 8060d72:	8b 15 18 d4 40 08    	mov    edx,DWORD PTR ds:0x840d418
 8060d78:	8b 04 85 60 43 06 08 	mov    eax,DWORD PTR [eax*4+0x8064360]
 8060d7f:	8b 04 90             	mov    eax,DWORD PTR [eax+edx*4]
 8060d82:	a3 a0 d2 20 08       	mov    ds:0x820d2a0,eax
 8060d87:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 8060d8c:	8b 04 85 20 d4 40 08 	mov    eax,DWORD PTR [eax*4+0x840d420]
 8060d93:	8b 15 c0 d3 20 08    	mov    edx,DWORD PTR ds:0x820d3c0
 8060d99:	89 10                	mov    DWORD PTR [eax],edx
 8060d9b:	8b 0d a0 d2 20 08    	mov    ecx,DWORD PTR ds:0x820d2a0
 8060da1:	c7 05 34 d4 40 08 50 	mov    DWORD PTR ds:0x840d434,0x860d450
 8060da8:	d4 60 08 
 8060dab:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 8060db2:	8b 15 00 43 06 08    	mov    edx,DWORD PTR ds:0x8064300
 8060db8:	89 10                	mov    DWORD PTR [eax],edx
 8060dba:	8b 15 04 43 06 08    	mov    edx,DWORD PTR ds:0x8064304
 8060dc0:	89 50 04             	mov    DWORD PTR [eax+0x4],edx
 8060dc3:	8b 15 08 43 06 08    	mov    edx,DWORD PTR ds:0x8064308
 8060dc9:	89 50 08             	mov    DWORD PTR [eax+0x8],edx
 8060dcc:	8b 15 0c 43 06 08    	mov    edx,DWORD PTR ds:0x806430c
 8060dd2:	89 50 0c             	mov    DWORD PTR [eax+0xc],edx
 8060dd5:	c7 05 34 d4 40 08 60 	mov    DWORD PTR ds:0x840d434,0x860d460
 8060ddc:	d4 60 08 
 8060ddf:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 8060de6:	8b 15 10 43 06 08    	mov    edx,DWORD PTR ds:0x8064310
 8060dec:	89 10                	mov    DWORD PTR [eax],edx
 8060dee:	8b 15 14 43 06 08    	mov    edx,DWORD PTR ds:0x8064314
 8060df4:	89 50 04             	mov    DWORD PTR [eax+0x4],edx
 8060df7:	8b 15 18 43 06 08    	mov    edx,DWORD PTR ds:0x8064318
 8060dfd:	89 50 08             	mov    DWORD PTR [eax+0x8],edx
 8060e00:	c7 05 34 d4 40 08 6c 	mov    DWORD PTR ds:0x840d434,0x860d46c
 8060e07:	d4 60 08 
 8060e0a:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 8060e11:	8b 15 20 43 06 08    	mov    edx,DWORD PTR ds:0x8064320
 8060e17:	89 10                	mov    DWORD PTR [eax],edx
 8060e19:	8b 15 24 43 06 08    	mov    edx,DWORD PTR ds:0x8064324
 8060e1f:	89 50 04             	mov    DWORD PTR [eax+0x4],edx
 8060e22:	8b 15 28 43 06 08    	mov    edx,DWORD PTR ds:0x8064328
 8060e28:	89 50 08             	mov    DWORD PTR [eax+0x8],edx
 8060e2b:	8b 15 2c 43 06 08    	mov    edx,DWORD PTR ds:0x806432c
 8060e31:	89 50 0c             	mov    DWORD PTR [eax+0xc],edx
 8060e34:	8b 15 30 43 06 08    	mov    edx,DWORD PTR ds:0x8064330
 8060e3a:	89 50 10             	mov    DWORD PTR [eax+0x10],edx
 8060e3d:	8b 15 34 43 06 08    	mov    edx,DWORD PTR ds:0x8064334
 8060e43:	89 50 14             	mov    DWORD PTR [eax+0x14],edx
 8060e46:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 8060e4b:	8b 04 85 10 d4 40 08 	mov    eax,DWORD PTR [eax*4+0x840d410]
 8060e52:	c7 00 00 00 00 00    	mov    DWORD PTR [eax],0x0
 8060e58:	c7 05 0c 43 06 08 00 	mov    DWORD PTR ds:0x806430c,0x0
 8060e5f:	00 00 00 
 8060e62:	a1 f4 d3 40 08       	mov    eax,ds:0x840d3f4
 8060e67:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060e6d:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060e73:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060e79:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060e7f:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060e85:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060e8b:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060e91:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060e97:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060e9d:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060ea3:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060ea9:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060eaf:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060eb5:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060ebb:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060ec1:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060ec7:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060ecd:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060ed3:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060ed9:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060edf:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060ee5:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060eeb:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060ef1:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060ef7:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060efd:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060f03:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060f09:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060f0f:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060f15:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060f1b:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060f21:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060f27:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060f2d:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060f33:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060f39:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060f3f:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060f45:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060f4b:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060f51:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060f57:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060f5d:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060f63:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060f69:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060f6f:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060f75:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060f7b:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060f81:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060f87:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060f8d:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060f93:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060f99:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060f9f:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060fa5:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060fab:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060fb1:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060fb7:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060fbd:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060fc3:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060fc9:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060fcf:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060fd5:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060fdb:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060fe1:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060fe7:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060fed:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060ff3:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8060ff9:	8b 15 18 d4 40 08    	mov    edx,DWORD PTR ds:0x840d418
 8060fff:	a3 34 d4 40 08       	mov    ds:0x840d434,eax
 8061004:	8b 04 95 30 d4 40 08 	mov    eax,DWORD PTR [edx*4+0x840d430]
 806100b:	8b 15 0c 43 06 08    	mov    edx,DWORD PTR ds:0x806430c
 8061011:	89 10                	mov    DWORD PTR [eax],edx
 8061013:	a1 28 d4 40 08       	mov    eax,ds:0x840d428
 8061018:	ba 13 10 06 88       	mov    edx,0x88061013
 806101d:	a3 b0 d2 20 08       	mov    ds:0x820d2b0,eax
 8061022:	89 15 b4 d2 20 08    	mov    DWORD PTR ds:0x820d2b4,edx
 8061028:	b8 00 00 00 00       	mov    eax,0x0
 806102d:	b9 00 00 00 00       	mov    ecx,0x0
 8061032:	ba 00 00 00 00       	mov    edx,0x0
 8061037:	a0 b0 d2 20 08       	mov    al,ds:0x820d2b0
 806103c:	8b 0c 85 c0 78 06 08 	mov    ecx,DWORD PTR [eax*4+0x80678c0]
 8061043:	8a 15 b4 d2 20 08    	mov    dl,BYTE PTR ds:0x820d2b4
 8061049:	8a 14 11             	mov    dl,BYTE PTR [ecx+edx*1]
 806104c:	89 15 a0 d2 20 08    	mov    DWORD PTR ds:0x820d2a0,edx
 8061052:	a0 b1 d2 20 08       	mov    al,ds:0x820d2b1
 8061057:	8b 0c 85 c0 78 06 08 	mov    ecx,DWORD PTR [eax*4+0x80678c0]
 806105e:	8a 15 b5 d2 20 08    	mov    dl,BYTE PTR ds:0x820d2b5
 8061064:	8a 14 11             	mov    dl,BYTE PTR [ecx+edx*1]
 8061067:	89 15 a4 d2 20 08    	mov    DWORD PTR ds:0x820d2a4,edx
 806106d:	a0 b2 d2 20 08       	mov    al,ds:0x820d2b2
 8061072:	8b 0c 85 c0 78 06 08 	mov    ecx,DWORD PTR [eax*4+0x80678c0]
 8061079:	8a 15 b6 d2 20 08    	mov    dl,BYTE PTR ds:0x820d2b6
 806107f:	8a 14 11             	mov    dl,BYTE PTR [ecx+edx*1]
 8061082:	89 15 a8 d2 20 08    	mov    DWORD PTR ds:0x820d2a8,edx
 8061088:	a0 b3 d2 20 08       	mov    al,ds:0x820d2b3
 806108d:	8b 0c 85 c0 78 06 08 	mov    ecx,DWORD PTR [eax*4+0x80678c0]
 8061094:	8a 15 b7 d2 20 08    	mov    dl,BYTE PTR ds:0x820d2b7
 806109a:	8a 14 11             	mov    dl,BYTE PTR [ecx+edx*1]
 806109d:	89 15 ac d2 20 08    	mov    DWORD PTR ds:0x820d2ac,edx
 80610a3:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 80610a8:	8b 15 a4 d2 20 08    	mov    edx,DWORD PTR ds:0x820d2a4
 80610ae:	8b 04 85 60 43 06 08 	mov    eax,DWORD PTR [eax*4+0x8064360]
 80610b5:	8b 04 90             	mov    eax,DWORD PTR [eax+edx*4]
 80610b8:	a3 a0 d2 20 08       	mov    ds:0x820d2a0,eax
 80610bd:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 80610c2:	8b 15 a8 d2 20 08    	mov    edx,DWORD PTR ds:0x820d2a8
 80610c8:	8b 04 85 60 43 06 08 	mov    eax,DWORD PTR [eax*4+0x8064360]
 80610cf:	8b 04 90             	mov    eax,DWORD PTR [eax+edx*4]
 80610d2:	a3 a0 d2 20 08       	mov    ds:0x820d2a0,eax
 80610d7:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 80610dc:	8b 15 ac d2 20 08    	mov    edx,DWORD PTR ds:0x820d2ac
 80610e2:	8b 04 85 60 43 06 08 	mov    eax,DWORD PTR [eax*4+0x8064360]
 80610e9:	8b 04 90             	mov    eax,DWORD PTR [eax+edx*4]
 80610ec:	a3 a0 d2 20 08       	mov    ds:0x820d2a0,eax
 80610f1:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 80610f6:	a3 a0 d2 20 08       	mov    ds:0x820d2a0,eax
 80610fb:	8b 0d a0 d2 20 08    	mov    ecx,DWORD PTR ds:0x820d2a0
 8061101:	c7 05 34 d4 40 08 00 	mov    DWORD PTR ds:0x840d434,0x8064300
 8061108:	43 06 08 
 806110b:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 8061112:	8b 15 50 d4 60 08    	mov    edx,DWORD PTR ds:0x860d450
 8061118:	89 10                	mov    DWORD PTR [eax],edx
 806111a:	c7 05 34 d4 40 08 04 	mov    DWORD PTR ds:0x840d434,0x8064304
 8061121:	43 06 08 
 8061124:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 806112b:	8b 15 54 d4 60 08    	mov    edx,DWORD PTR ds:0x860d454
 8061131:	89 10                	mov    DWORD PTR [eax],edx
 8061133:	c7 05 34 d4 40 08 08 	mov    DWORD PTR ds:0x840d434,0x8064308
 806113a:	43 06 08 
 806113d:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 8061144:	8b 15 58 d4 60 08    	mov    edx,DWORD PTR ds:0x860d458
 806114a:	89 10                	mov    DWORD PTR [eax],edx
 806114c:	c7 05 34 d4 40 08 0c 	mov    DWORD PTR ds:0x840d434,0x806430c
 8061153:	43 06 08 
 8061156:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 806115d:	8b 15 5c d4 60 08    	mov    edx,DWORD PTR ds:0x860d45c
 8061163:	89 10                	mov    DWORD PTR [eax],edx
 8061165:	c7 05 34 d4 40 08 10 	mov    DWORD PTR ds:0x840d434,0x8064310
 806116c:	43 06 08 
 806116f:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 8061176:	8b 15 60 d4 60 08    	mov    edx,DWORD PTR ds:0x860d460
 806117c:	89 10                	mov    DWORD PTR [eax],edx
 806117e:	c7 05 34 d4 40 08 14 	mov    DWORD PTR ds:0x840d434,0x8064314
 8061185:	43 06 08 
 8061188:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 806118f:	8b 15 64 d4 60 08    	mov    edx,DWORD PTR ds:0x860d464
 8061195:	89 10                	mov    DWORD PTR [eax],edx
 8061197:	c7 05 34 d4 40 08 18 	mov    DWORD PTR ds:0x840d434,0x8064318
 806119e:	43 06 08 
 80611a1:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 80611a8:	8b 15 68 d4 60 08    	mov    edx,DWORD PTR ds:0x860d468
 80611ae:	89 10                	mov    DWORD PTR [eax],edx
 80611b0:	c7 05 34 d4 40 08 20 	mov    DWORD PTR ds:0x840d434,0x8064320
 80611b7:	43 06 08 
 80611ba:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 80611c1:	8b 15 6c d4 60 08    	mov    edx,DWORD PTR ds:0x860d46c
 80611c7:	89 10                	mov    DWORD PTR [eax],edx
 80611c9:	8b 15 70 d4 60 08    	mov    edx,DWORD PTR ds:0x860d470
 80611cf:	89 50 04             	mov    DWORD PTR [eax+0x4],edx
 80611d2:	c7 05 34 d4 40 08 28 	mov    DWORD PTR ds:0x840d434,0x8064328
 80611d9:	43 06 08 
 80611dc:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 80611e3:	8b 15 74 d4 60 08    	mov    edx,DWORD PTR ds:0x860d474
 80611e9:	89 10                	mov    DWORD PTR [eax],edx
 80611eb:	8b 15 78 d4 60 08    	mov    edx,DWORD PTR ds:0x860d478
 80611f1:	89 50 04             	mov    DWORD PTR [eax+0x4],edx
 80611f4:	c7 05 34 d4 40 08 30 	mov    DWORD PTR ds:0x840d434,0x8064330
 80611fb:	43 06 08 
 80611fe:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 8061205:	8b 15 7c d4 60 08    	mov    edx,DWORD PTR ds:0x860d47c
 806120b:	89 10                	mov    DWORD PTR [eax],edx
 806120d:	8b 15 80 d4 60 08    	mov    edx,DWORD PTR ds:0x860d480
 8061213:	89 50 04             	mov    DWORD PTR [eax+0x4],edx
 8061216:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 806121b:	8b 04 85 10 d4 40 08 	mov    eax,DWORD PTR [eax*4+0x840d410]
 8061222:	c7 00 01 00 00 00    	mov    DWORD PTR [eax],0x1
 8061228:	a1 28 d4 40 08       	mov    eax,ds:0x840d428
 806122d:	ba 28 12 06 88       	mov    edx,0x88061228
 8061232:	a3 b0 d2 20 08       	mov    ds:0x820d2b0,eax
 8061237:	89 15 b4 d2 20 08    	mov    DWORD PTR ds:0x820d2b4,edx
 806123d:	b8 00 00 00 00       	mov    eax,0x0
 8061242:	b9 00 00 00 00       	mov    ecx,0x0
 8061247:	ba 00 00 00 00       	mov    edx,0x0
 806124c:	a0 b0 d2 20 08       	mov    al,ds:0x820d2b0
 8061251:	8b 0c 85 c0 78 06 08 	mov    ecx,DWORD PTR [eax*4+0x80678c0]
 8061258:	8a 15 b4 d2 20 08    	mov    dl,BYTE PTR ds:0x820d2b4
 806125e:	8a 14 11             	mov    dl,BYTE PTR [ecx+edx*1]
 8061261:	89 15 a0 d2 20 08    	mov    DWORD PTR ds:0x820d2a0,edx
 8061267:	a0 b1 d2 20 08       	mov    al,ds:0x820d2b1
 806126c:	8b 0c 85 c0 78 06 08 	mov    ecx,DWORD PTR [eax*4+0x80678c0]
 8061273:	8a 15 b5 d2 20 08    	mov    dl,BYTE PTR ds:0x820d2b5
 8061279:	8a 14 11             	mov    dl,BYTE PTR [ecx+edx*1]
 806127c:	89 15 a4 d2 20 08    	mov    DWORD PTR ds:0x820d2a4,edx
 8061282:	a0 b2 d2 20 08       	mov    al,ds:0x820d2b2
 8061287:	8b 0c 85 c0 78 06 08 	mov    ecx,DWORD PTR [eax*4+0x80678c0]
 806128e:	8a 15 b6 d2 20 08    	mov    dl,BYTE PTR ds:0x820d2b6
 8061294:	8a 14 11             	mov    dl,BYTE PTR [ecx+edx*1]
 8061297:	89 15 a8 d2 20 08    	mov    DWORD PTR ds:0x820d2a8,edx
 806129d:	a0 b3 d2 20 08       	mov    al,ds:0x820d2b3
 80612a2:	8b 0c 85 c0 78 06 08 	mov    ecx,DWORD PTR [eax*4+0x80678c0]
 80612a9:	8a 15 b7 d2 20 08    	mov    dl,BYTE PTR ds:0x820d2b7
 80612af:	8a 14 11             	mov    dl,BYTE PTR [ecx+edx*1]
 80612b2:	89 15 ac d2 20 08    	mov    DWORD PTR ds:0x820d2ac,edx
 80612b8:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 80612bd:	8b 15 a4 d2 20 08    	mov    edx,DWORD PTR ds:0x820d2a4
 80612c3:	8b 04 85 60 43 06 08 	mov    eax,DWORD PTR [eax*4+0x8064360]
 80612ca:	8b 04 90             	mov    eax,DWORD PTR [eax+edx*4]
 80612cd:	a3 a0 d2 20 08       	mov    ds:0x820d2a0,eax
 80612d2:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 80612d7:	8b 15 a8 d2 20 08    	mov    edx,DWORD PTR ds:0x820d2a8
 80612dd:	8b 04 85 60 43 06 08 	mov    eax,DWORD PTR [eax*4+0x8064360]
 80612e4:	8b 04 90             	mov    eax,DWORD PTR [eax+edx*4]
 80612e7:	a3 a0 d2 20 08       	mov    ds:0x820d2a0,eax
 80612ec:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 80612f1:	8b 15 ac d2 20 08    	mov    edx,DWORD PTR ds:0x820d2ac
 80612f7:	8b 04 85 60 43 06 08 	mov    eax,DWORD PTR [eax*4+0x8064360]
 80612fe:	8b 04 90             	mov    eax,DWORD PTR [eax+edx*4]
 8061301:	a3 a0 d2 20 08       	mov    ds:0x820d2a0,eax
 8061306:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 806130b:	a3 a0 d2 20 08       	mov    ds:0x820d2a0,eax
 8061310:	8b 0d a0 d2 20 08    	mov    ecx,DWORD PTR ds:0x820d2a0
 8061316:	c7 05 34 d4 40 08 00 	mov    DWORD PTR ds:0x840d434,0x8064300
 806131d:	43 06 08 
 8061320:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 8061327:	8b 15 50 d4 60 08    	mov    edx,DWORD PTR ds:0x860d450
 806132d:	89 10                	mov    DWORD PTR [eax],edx
 806132f:	c7 05 34 d4 40 08 04 	mov    DWORD PTR ds:0x840d434,0x8064304
 8061336:	43 06 08 
 8061339:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 8061340:	8b 15 54 d4 60 08    	mov    edx,DWORD PTR ds:0x860d454
 8061346:	89 10                	mov    DWORD PTR [eax],edx
 8061348:	c7 05 34 d4 40 08 08 	mov    DWORD PTR ds:0x840d434,0x8064308
 806134f:	43 06 08 
 8061352:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 8061359:	8b 15 58 d4 60 08    	mov    edx,DWORD PTR ds:0x860d458
 806135f:	89 10                	mov    DWORD PTR [eax],edx
 8061361:	c7 05 34 d4 40 08 0c 	mov    DWORD PTR ds:0x840d434,0x806430c
 8061368:	43 06 08 
 806136b:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 8061372:	8b 15 5c d4 60 08    	mov    edx,DWORD PTR ds:0x860d45c
 8061378:	89 10                	mov    DWORD PTR [eax],edx
 806137a:	c7 05 34 d4 40 08 10 	mov    DWORD PTR ds:0x840d434,0x8064310
 8061381:	43 06 08 
 8061384:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 806138b:	8b 15 60 d4 60 08    	mov    edx,DWORD PTR ds:0x860d460
 8061391:	89 10                	mov    DWORD PTR [eax],edx
 8061393:	c7 05 34 d4 40 08 14 	mov    DWORD PTR ds:0x840d434,0x8064314
 806139a:	43 06 08 
 806139d:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 80613a4:	8b 15 64 d4 60 08    	mov    edx,DWORD PTR ds:0x860d464
 80613aa:	89 10                	mov    DWORD PTR [eax],edx
 80613ac:	c7 05 34 d4 40 08 18 	mov    DWORD PTR ds:0x840d434,0x8064318
 80613b3:	43 06 08 
 80613b6:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 80613bd:	8b 15 68 d4 60 08    	mov    edx,DWORD PTR ds:0x860d468
 80613c3:	89 10                	mov    DWORD PTR [eax],edx
 80613c5:	c7 05 34 d4 40 08 20 	mov    DWORD PTR ds:0x840d434,0x8064320
 80613cc:	43 06 08 
 80613cf:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 80613d6:	8b 15 6c d4 60 08    	mov    edx,DWORD PTR ds:0x860d46c
 80613dc:	89 10                	mov    DWORD PTR [eax],edx
 80613de:	8b 15 70 d4 60 08    	mov    edx,DWORD PTR ds:0x860d470
 80613e4:	89 50 04             	mov    DWORD PTR [eax+0x4],edx
 80613e7:	c7 05 34 d4 40 08 28 	mov    DWORD PTR ds:0x840d434,0x8064328
 80613ee:	43 06 08 
 80613f1:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 80613f8:	8b 15 74 d4 60 08    	mov    edx,DWORD PTR ds:0x860d474
 80613fe:	89 10                	mov    DWORD PTR [eax],edx
 8061400:	8b 15 78 d4 60 08    	mov    edx,DWORD PTR ds:0x860d478
 8061406:	89 50 04             	mov    DWORD PTR [eax+0x4],edx
 8061409:	c7 05 34 d4 40 08 30 	mov    DWORD PTR ds:0x840d434,0x8064330
 8061410:	43 06 08 
 8061413:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 806141a:	8b 15 7c d4 60 08    	mov    edx,DWORD PTR ds:0x860d47c
 8061420:	89 10                	mov    DWORD PTR [eax],edx
 8061422:	8b 15 80 d4 60 08    	mov    edx,DWORD PTR ds:0x860d480
 8061428:	89 50 04             	mov    DWORD PTR [eax+0x4],edx
 806142b:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 8061430:	8b 04 85 10 d4 40 08 	mov    eax,DWORD PTR [eax*4+0x840d410]
 8061437:	c7 00 01 00 00 00    	mov    DWORD PTR [eax],0x1
 806143d:	a1 f4 d3 40 08       	mov    eax,ds:0x840d3f4
 8061442:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8061448:	a3 0c 43 06 08       	mov    ds:0x806430c,eax
 806144d:	a1 0c 43 06 08       	mov    eax,ds:0x806430c
 8061452:	8b 15 18 d4 40 08    	mov    edx,DWORD PTR ds:0x840d418
 8061458:	a3 34 d4 40 08       	mov    ds:0x840d434,eax
 806145d:	8b 04 95 30 d4 40 08 	mov    eax,DWORD PTR [edx*4+0x840d430]
 8061464:	8b 00                	mov    eax,DWORD PTR [eax]
 8061466:	a3 0c 43 06 08       	mov    ds:0x806430c,eax
 806146b:	c7 05 08 43 06 08 01 	mov    DWORD PTR ds:0x8064308,0x1
 8061472:	00 00 00 
 8061475:	a1 0c 43 06 08       	mov    eax,ds:0x806430c
 806147a:	8b 15 08 43 06 08    	mov    edx,DWORD PTR ds:0x8064308
 8061480:	a3 b0 d2 20 08       	mov    ds:0x820d2b0,eax
 8061485:	89 15 b4 d2 20 08    	mov    DWORD PTR ds:0x820d2b4,edx
 806148b:	b8 00 00 00 00       	mov    eax,0x0
 8061490:	b9 00 00 00 00       	mov    ecx,0x0
 8061495:	c7 05 c0 d2 20 08 00 	mov    DWORD PTR ds:0x820d2c0,0x0
 806149c:	00 00 00 
 806149f:	66 a1 b0 d2 20 08    	mov    ax,ds:0x820d2b0
 80614a5:	66 8b 0d b4 d2 20 08 	mov    cx,WORD PTR ds:0x820d2b4
 80614ac:	8b 14 85 f0 81 07 08 	mov    edx,DWORD PTR [eax*4+0x80781f0]
 80614b3:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 80614b6:	66 8b 0d c2 d2 20 08 	mov    cx,WORD PTR ds:0x820d2c2
 80614bd:	8b 14 95 f0 81 07 08 	mov    edx,DWORD PTR [edx*4+0x80781f0]
 80614c4:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 80614c7:	66 89 15 b8 d2 20 08 	mov    WORD PTR ds:0x820d2b8,dx
 80614ce:	89 15 c0 d2 20 08    	mov    DWORD PTR ds:0x820d2c0,edx
 80614d4:	66 a1 b2 d2 20 08    	mov    ax,ds:0x820d2b2
 80614da:	66 8b 0d b6 d2 20 08 	mov    cx,WORD PTR ds:0x820d2b6
 80614e1:	8b 14 85 f0 81 07 08 	mov    edx,DWORD PTR [eax*4+0x80781f0]
 80614e8:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 80614eb:	66 8b 0d c2 d2 20 08 	mov    cx,WORD PTR ds:0x820d2c2
 80614f2:	8b 14 95 f0 81 07 08 	mov    edx,DWORD PTR [edx*4+0x80781f0]
 80614f9:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 80614fc:	66 89 15 ba d2 20 08 	mov    WORD PTR ds:0x820d2ba,dx
 8061503:	89 15 c0 d2 20 08    	mov    DWORD PTR ds:0x820d2c0,edx
 8061509:	a1 b8 d2 20 08       	mov    eax,ds:0x820d2b8
 806150e:	a3 0c 43 06 08       	mov    ds:0x806430c,eax
 8061513:	a1 f4 d3 40 08       	mov    eax,ds:0x840d3f4
 8061518:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 806151e:	8b 15 18 d4 40 08    	mov    edx,DWORD PTR ds:0x840d418
 8061524:	a3 34 d4 40 08       	mov    ds:0x840d434,eax
 8061529:	8b 04 95 30 d4 40 08 	mov    eax,DWORD PTR [edx*4+0x840d430]
 8061530:	8b 15 0c 43 06 08    	mov    edx,DWORD PTR ds:0x806430c
 8061536:	89 10                	mov    DWORD PTR [eax],edx
 8061538:	a1 f4 d3 40 08       	mov    eax,ds:0x840d3f4
 806153d:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8061543:	a3 0c 43 06 08       	mov    ds:0x806430c,eax
 8061548:	a1 0c 43 06 08       	mov    eax,ds:0x806430c
 806154d:	8b 15 18 d4 40 08    	mov    edx,DWORD PTR ds:0x840d418
 8061553:	a3 34 d4 40 08       	mov    ds:0x840d434,eax
 8061558:	8b 04 95 30 d4 40 08 	mov    eax,DWORD PTR [edx*4+0x840d430]
 806155f:	8b 00                	mov    eax,DWORD PTR [eax]
 8061561:	a3 0c 43 06 08       	mov    ds:0x806430c,eax
 8061566:	c7 05 08 43 06 08 1e 	mov    DWORD PTR ds:0x8064308,0x1e
 806156d:	00 00 00 
 8061570:	a1 0c 43 06 08       	mov    eax,ds:0x806430c
 8061575:	8b 15 08 43 06 08    	mov    edx,DWORD PTR ds:0x8064308
 806157b:	b9 7e 06 06 88       	mov    ecx,0x8806067e
 8061580:	89 0d c0 d3 20 08    	mov    DWORD PTR ds:0x820d3c0,ecx
 8061586:	a3 b0 d2 20 08       	mov    ds:0x820d2b0,eax
 806158b:	89 15 b4 d2 20 08    	mov    DWORD PTR ds:0x820d2b4,edx
 8061591:	89 15 50 d3 20 08    	mov    DWORD PTR ds:0x820d350,edx
 8061597:	b8 00 00 00 00       	mov    eax,0x0
 806159c:	b9 00 00 00 00       	mov    ecx,0x0
 80615a1:	c7 05 c0 d2 20 08 01 	mov    DWORD PTR ds:0x820d2c0,0x1
 80615a8:	00 00 00 
 80615ab:	66 a1 b0 d2 20 08    	mov    ax,ds:0x820d2b0
 80615b1:	66 8b 0d b4 d2 20 08 	mov    cx,WORD PTR ds:0x820d2b4
 80615b8:	66 8b 0c 4d 10 83 17 	mov    cx,WORD PTR [ecx*2+0x8178310]
 80615bf:	08 
 80615c0:	8b 14 85 f0 81 07 08 	mov    edx,DWORD PTR [eax*4+0x80781f0]
 80615c7:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 80615ca:	8b 14 95 f0 81 07 08 	mov    edx,DWORD PTR [edx*4+0x80781f0]
 80615d1:	8b 0d c0 d2 20 08    	mov    ecx,DWORD PTR ds:0x820d2c0
 80615d7:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 80615da:	66 89 15 b8 d2 20 08 	mov    WORD PTR ds:0x820d2b8,dx
 80615e1:	89 15 be d2 20 08    	mov    DWORD PTR ds:0x820d2be,edx
 80615e7:	66 a1 b2 d2 20 08    	mov    ax,ds:0x820d2b2
 80615ed:	66 8b 0d b6 d2 20 08 	mov    cx,WORD PTR ds:0x820d2b6
 80615f4:	66 8b 0c 4d 10 83 17 	mov    cx,WORD PTR [ecx*2+0x8178310]
 80615fb:	08 
 80615fc:	8b 14 85 f0 81 07 08 	mov    edx,DWORD PTR [eax*4+0x80781f0]
 8061603:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 8061606:	8b 14 95 f0 81 07 08 	mov    edx,DWORD PTR [edx*4+0x80781f0]
 806160d:	8b 0d c0 d2 20 08    	mov    ecx,DWORD PTR ds:0x820d2c0
 8061613:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 8061616:	66 89 15 ba d2 20 08 	mov    WORD PTR ds:0x820d2ba,dx
 806161d:	89 15 be d2 20 08    	mov    DWORD PTR ds:0x820d2be,edx
 8061623:	a1 50 d3 20 08       	mov    eax,ds:0x820d350
 8061628:	a3 b4 d2 20 08       	mov    ds:0x820d2b4,eax
 806162d:	b8 00 00 00 00       	mov    eax,0x0
 8061632:	a0 c0 d2 20 08       	mov    al,ds:0x820d2c0
 8061637:	8a 80 d0 45 06 08    	mov    al,BYTE PTR [eax+0x80645d0]
 806163d:	a2 bc d3 20 08       	mov    ds:0x820d3bc,al
 8061642:	a0 bb d2 20 08       	mov    al,ds:0x820d2bb
 8061647:	8b 04 85 50 64 06 08 	mov    eax,DWORD PTR [eax*4+0x8066450]
 806164e:	a2 b4 d3 20 08       	mov    ds:0x820d3b4,al
 8061653:	b8 00 00 00 00       	mov    eax,0x0
 8061658:	ba 00 00 00 00       	mov    edx,0x0
 806165d:	8a 15 b8 d2 20 08    	mov    dl,BYTE PTR ds:0x820d2b8
 8061663:	8a 84 02 c0 43 06 08 	mov    al,BYTE PTR [edx+eax*1+0x80643c0]
 806166a:	8a 15 b9 d2 20 08    	mov    dl,BYTE PTR ds:0x820d2b9
 8061670:	8a 84 02 c0 43 06 08 	mov    al,BYTE PTR [edx+eax*1+0x80643c0]
 8061677:	8a 15 ba d2 20 08    	mov    dl,BYTE PTR ds:0x820d2ba
 806167d:	8a 84 02 c0 43 06 08 	mov    al,BYTE PTR [edx+eax*1+0x80643c0]
 8061684:	8a 15 bb d2 20 08    	mov    dl,BYTE PTR ds:0x820d2bb
 806168a:	8a 84 02 c0 43 06 08 	mov    al,BYTE PTR [edx+eax*1+0x80643c0]
 8061691:	8a 80 d0 45 06 08    	mov    al,BYTE PTR [eax+0x80645d0]
 8061697:	a2 b0 d3 20 08       	mov    ds:0x820d3b0,al
 806169c:	ba 40 d2 20 08       	mov    edx,0x820d240
 80616a1:	a0 b3 d2 20 08       	mov    al,ds:0x820d2b3
 80616a6:	8b 04 85 50 64 06 08 	mov    eax,DWORD PTR [eax*4+0x8066450]
 80616ad:	8b 14 82             	mov    edx,DWORD PTR [edx+eax*4]
 80616b0:	a0 b7 d2 20 08       	mov    al,ds:0x820d2b7
 80616b5:	8b 04 85 50 64 06 08 	mov    eax,DWORD PTR [eax*4+0x8066450]
 80616bc:	8b 14 82             	mov    edx,DWORD PTR [edx+eax*4]
 80616bf:	a0 bb d2 20 08       	mov    al,ds:0x820d2bb
 80616c4:	8b 04 85 50 64 06 08 	mov    eax,DWORD PTR [eax*4+0x8066450]
 80616cb:	8b 14 82             	mov    edx,DWORD PTR [edx+eax*4]
 80616ce:	8b 12                	mov    edx,DWORD PTR [edx]
 80616d0:	88 15 b8 d3 20 08    	mov    BYTE PTR ds:0x820d3b8,dl
 80616d6:	a1 b4 d3 20 08       	mov    eax,ds:0x820d3b4
 80616db:	8b 15 b8 d3 20 08    	mov    edx,DWORD PTR ds:0x820d3b8
 80616e1:	8b 04 85 80 43 06 08 	mov    eax,DWORD PTR [eax*4+0x8064380]
 80616e8:	8b 04 90             	mov    eax,DWORD PTR [eax+edx*4]
 80616eb:	a3 a0 d2 20 08       	mov    ds:0x820d2a0,eax
 80616f0:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 80616f5:	8b 15 18 d4 40 08    	mov    edx,DWORD PTR ds:0x840d418
 80616fb:	8b 04 85 60 43 06 08 	mov    eax,DWORD PTR [eax*4+0x8064360]
 8061702:	8b 04 90             	mov    eax,DWORD PTR [eax+edx*4]
 8061705:	a3 a0 d2 20 08       	mov    ds:0x820d2a0,eax
 806170a:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 806170f:	8b 04 85 20 d4 40 08 	mov    eax,DWORD PTR [eax*4+0x840d420]
 8061716:	8b 15 c0 d3 20 08    	mov    edx,DWORD PTR ds:0x820d3c0
 806171c:	89 10                	mov    DWORD PTR [eax],edx
 806171e:	8b 0d a0 d2 20 08    	mov    ecx,DWORD PTR ds:0x820d2a0
 8061724:	c7 05 34 d4 40 08 50 	mov    DWORD PTR ds:0x840d434,0x860d450
 806172b:	d4 60 08 
 806172e:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 8061735:	8b 15 00 43 06 08    	mov    edx,DWORD PTR ds:0x8064300
 806173b:	89 10                	mov    DWORD PTR [eax],edx
 806173d:	8b 15 04 43 06 08    	mov    edx,DWORD PTR ds:0x8064304
 8061743:	89 50 04             	mov    DWORD PTR [eax+0x4],edx
 8061746:	8b 15 08 43 06 08    	mov    edx,DWORD PTR ds:0x8064308
 806174c:	89 50 08             	mov    DWORD PTR [eax+0x8],edx
 806174f:	8b 15 0c 43 06 08    	mov    edx,DWORD PTR ds:0x806430c
 8061755:	89 50 0c             	mov    DWORD PTR [eax+0xc],edx
 8061758:	c7 05 34 d4 40 08 60 	mov    DWORD PTR ds:0x840d434,0x860d460
 806175f:	d4 60 08 
 8061762:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 8061769:	8b 15 10 43 06 08    	mov    edx,DWORD PTR ds:0x8064310
 806176f:	89 10                	mov    DWORD PTR [eax],edx
 8061771:	8b 15 14 43 06 08    	mov    edx,DWORD PTR ds:0x8064314
 8061777:	89 50 04             	mov    DWORD PTR [eax+0x4],edx
 806177a:	8b 15 18 43 06 08    	mov    edx,DWORD PTR ds:0x8064318
 8061780:	89 50 08             	mov    DWORD PTR [eax+0x8],edx
 8061783:	c7 05 34 d4 40 08 6c 	mov    DWORD PTR ds:0x840d434,0x860d46c
 806178a:	d4 60 08 
 806178d:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 8061794:	8b 15 20 43 06 08    	mov    edx,DWORD PTR ds:0x8064320
 806179a:	89 10                	mov    DWORD PTR [eax],edx
 806179c:	8b 15 24 43 06 08    	mov    edx,DWORD PTR ds:0x8064324
 80617a2:	89 50 04             	mov    DWORD PTR [eax+0x4],edx
 80617a5:	8b 15 28 43 06 08    	mov    edx,DWORD PTR ds:0x8064328
 80617ab:	89 50 08             	mov    DWORD PTR [eax+0x8],edx
 80617ae:	8b 15 2c 43 06 08    	mov    edx,DWORD PTR ds:0x806432c
 80617b4:	89 50 0c             	mov    DWORD PTR [eax+0xc],edx
 80617b7:	8b 15 30 43 06 08    	mov    edx,DWORD PTR ds:0x8064330
 80617bd:	89 50 10             	mov    DWORD PTR [eax+0x10],edx
 80617c0:	8b 15 34 43 06 08    	mov    edx,DWORD PTR ds:0x8064334
 80617c6:	89 50 14             	mov    DWORD PTR [eax+0x14],edx
 80617c9:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 80617ce:	8b 04 85 10 d4 40 08 	mov    eax,DWORD PTR [eax*4+0x840d410]
 80617d5:	c7 00 00 00 00 00    	mov    DWORD PTR [eax],0x0
 80617db:	a1 f4 d3 40 08       	mov    eax,ds:0x840d3f4
 80617e0:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 80617e6:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 80617ec:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 80617f2:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 80617f8:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 80617fe:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8061804:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 806180a:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8061810:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8061816:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 806181c:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8061822:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8061828:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 806182e:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8061834:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 806183a:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8061840:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8061846:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 806184c:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8061852:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8061858:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 806185e:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8061864:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 806186a:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8061870:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8061876:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 806187c:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8061882:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8061888:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 806188e:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8061894:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 806189a:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 80618a0:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 80618a6:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 80618ac:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 80618b2:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 80618b8:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 80618be:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 80618c4:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 80618ca:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 80618d0:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 80618d6:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 80618dc:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 80618e2:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 80618e8:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 80618ee:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 80618f4:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 80618fa:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8061900:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8061906:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 806190c:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8061912:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8061918:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 806191e:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8061924:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 806192a:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8061930:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8061936:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 806193c:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8061942:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8061948:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 806194e:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8061954:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 806195a:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8061960:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8061966:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 806196c:	8b 80 98 ff df ff    	mov    eax,DWORD PTR [eax-0x200068]
 8061972:	a3 0c 43 06 08       	mov    ds:0x806430c,eax
 8061977:	a1 0c 43 06 08       	mov    eax,ds:0x806430c
 806197c:	8b 15 18 d4 40 08    	mov    edx,DWORD PTR ds:0x840d418
 8061982:	a3 34 d4 40 08       	mov    ds:0x840d434,eax
 8061987:	8b 04 95 30 d4 40 08 	mov    eax,DWORD PTR [edx*4+0x840d430]
 806198e:	8b 00                	mov    eax,DWORD PTR [eax]
 8061990:	a3 0c 43 06 08       	mov    ds:0x806430c,eax
 8061995:	c7 05 08 43 06 08 00 	mov    DWORD PTR ds:0x8064308,0x0
 806199c:	00 00 00 
 806199f:	a1 0c 43 06 08       	mov    eax,ds:0x806430c
 80619a4:	8b 15 08 43 06 08    	mov    edx,DWORD PTR ds:0x8064308
 80619aa:	b9 93 1e 06 88       	mov    ecx,0x88061e93
 80619af:	89 0d c0 d3 20 08    	mov    DWORD PTR ds:0x820d3c0,ecx
 80619b5:	a3 b0 d2 20 08       	mov    ds:0x820d2b0,eax
 80619ba:	89 15 b4 d2 20 08    	mov    DWORD PTR ds:0x820d2b4,edx
 80619c0:	89 15 50 d3 20 08    	mov    DWORD PTR ds:0x820d350,edx
 80619c6:	b8 00 00 00 00       	mov    eax,0x0
 80619cb:	b9 00 00 00 00       	mov    ecx,0x0
 80619d0:	c7 05 c0 d2 20 08 01 	mov    DWORD PTR ds:0x820d2c0,0x1
 80619d7:	00 00 00 
 80619da:	66 a1 b0 d2 20 08    	mov    ax,ds:0x820d2b0
 80619e0:	66 8b 0d b4 d2 20 08 	mov    cx,WORD PTR ds:0x820d2b4
 80619e7:	66 8b 0c 4d 10 83 17 	mov    cx,WORD PTR [ecx*2+0x8178310]
 80619ee:	08 
 80619ef:	8b 14 85 f0 81 07 08 	mov    edx,DWORD PTR [eax*4+0x80781f0]
 80619f6:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 80619f9:	8b 14 95 f0 81 07 08 	mov    edx,DWORD PTR [edx*4+0x80781f0]
 8061a00:	8b 0d c0 d2 20 08    	mov    ecx,DWORD PTR ds:0x820d2c0
 8061a06:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 8061a09:	66 89 15 b8 d2 20 08 	mov    WORD PTR ds:0x820d2b8,dx
 8061a10:	89 15 be d2 20 08    	mov    DWORD PTR ds:0x820d2be,edx
 8061a16:	66 a1 b2 d2 20 08    	mov    ax,ds:0x820d2b2
 8061a1c:	66 8b 0d b6 d2 20 08 	mov    cx,WORD PTR ds:0x820d2b6
 8061a23:	66 8b 0c 4d 10 83 17 	mov    cx,WORD PTR [ecx*2+0x8178310]
 8061a2a:	08 
 8061a2b:	8b 14 85 f0 81 07 08 	mov    edx,DWORD PTR [eax*4+0x80781f0]
 8061a32:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 8061a35:	8b 14 95 f0 81 07 08 	mov    edx,DWORD PTR [edx*4+0x80781f0]
 8061a3c:	8b 0d c0 d2 20 08    	mov    ecx,DWORD PTR ds:0x820d2c0
 8061a42:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 8061a45:	66 89 15 ba d2 20 08 	mov    WORD PTR ds:0x820d2ba,dx
 8061a4c:	89 15 be d2 20 08    	mov    DWORD PTR ds:0x820d2be,edx
 8061a52:	a1 50 d3 20 08       	mov    eax,ds:0x820d350
 8061a57:	a3 b4 d2 20 08       	mov    ds:0x820d2b4,eax
 8061a5c:	b8 00 00 00 00       	mov    eax,0x0
 8061a61:	a0 c0 d2 20 08       	mov    al,ds:0x820d2c0
 8061a66:	8a 80 d0 45 06 08    	mov    al,BYTE PTR [eax+0x80645d0]
 8061a6c:	a2 bc d3 20 08       	mov    ds:0x820d3bc,al
 8061a71:	a0 bb d2 20 08       	mov    al,ds:0x820d2bb
 8061a76:	8b 04 85 50 64 06 08 	mov    eax,DWORD PTR [eax*4+0x8066450]
 8061a7d:	a2 b4 d3 20 08       	mov    ds:0x820d3b4,al
 8061a82:	b8 00 00 00 00       	mov    eax,0x0
 8061a87:	ba 00 00 00 00       	mov    edx,0x0
 8061a8c:	8a 15 b8 d2 20 08    	mov    dl,BYTE PTR ds:0x820d2b8
 8061a92:	8a 84 02 c0 43 06 08 	mov    al,BYTE PTR [edx+eax*1+0x80643c0]
 8061a99:	8a 15 b9 d2 20 08    	mov    dl,BYTE PTR ds:0x820d2b9
 8061a9f:	8a 84 02 c0 43 06 08 	mov    al,BYTE PTR [edx+eax*1+0x80643c0]
 8061aa6:	8a 15 ba d2 20 08    	mov    dl,BYTE PTR ds:0x820d2ba
 8061aac:	8a 84 02 c0 43 06 08 	mov    al,BYTE PTR [edx+eax*1+0x80643c0]
 8061ab3:	8a 15 bb d2 20 08    	mov    dl,BYTE PTR ds:0x820d2bb
 8061ab9:	8a 84 02 c0 43 06 08 	mov    al,BYTE PTR [edx+eax*1+0x80643c0]
 8061ac0:	8a 80 d0 45 06 08    	mov    al,BYTE PTR [eax+0x80645d0]
 8061ac6:	a2 b0 d3 20 08       	mov    ds:0x820d3b0,al
 8061acb:	ba 40 d2 20 08       	mov    edx,0x820d240
 8061ad0:	a0 b3 d2 20 08       	mov    al,ds:0x820d2b3
 8061ad5:	8b 04 85 50 64 06 08 	mov    eax,DWORD PTR [eax*4+0x8066450]
 8061adc:	8b 14 82             	mov    edx,DWORD PTR [edx+eax*4]
 8061adf:	a0 b7 d2 20 08       	mov    al,ds:0x820d2b7
 8061ae4:	8b 04 85 50 64 06 08 	mov    eax,DWORD PTR [eax*4+0x8066450]
 8061aeb:	8b 14 82             	mov    edx,DWORD PTR [edx+eax*4]
 8061aee:	a0 bb d2 20 08       	mov    al,ds:0x820d2bb
 8061af3:	8b 04 85 50 64 06 08 	mov    eax,DWORD PTR [eax*4+0x8066450]
 8061afa:	8b 14 82             	mov    edx,DWORD PTR [edx+eax*4]
 8061afd:	8b 12                	mov    edx,DWORD PTR [edx]
 8061aff:	88 15 b8 d3 20 08    	mov    BYTE PTR ds:0x820d3b8,dl
 8061b05:	a1 b0 d3 20 08       	mov    eax,ds:0x820d3b0
 8061b0a:	8b 15 18 d4 40 08    	mov    edx,DWORD PTR ds:0x840d418
 8061b10:	8b 04 85 60 43 06 08 	mov    eax,DWORD PTR [eax*4+0x8064360]
 8061b17:	8b 04 90             	mov    eax,DWORD PTR [eax+edx*4]
 8061b1a:	a3 a0 d2 20 08       	mov    ds:0x820d2a0,eax
 8061b1f:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 8061b24:	8b 04 85 20 d4 40 08 	mov    eax,DWORD PTR [eax*4+0x840d420]
 8061b2b:	8b 15 c0 d3 20 08    	mov    edx,DWORD PTR ds:0x820d3c0
 8061b31:	89 10                	mov    DWORD PTR [eax],edx
 8061b33:	8b 0d a0 d2 20 08    	mov    ecx,DWORD PTR ds:0x820d2a0
 8061b39:	c7 05 34 d4 40 08 50 	mov    DWORD PTR ds:0x840d434,0x860d450
 8061b40:	d4 60 08 
 8061b43:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 8061b4a:	8b 15 00 43 06 08    	mov    edx,DWORD PTR ds:0x8064300
 8061b50:	89 10                	mov    DWORD PTR [eax],edx
 8061b52:	8b 15 04 43 06 08    	mov    edx,DWORD PTR ds:0x8064304
 8061b58:	89 50 04             	mov    DWORD PTR [eax+0x4],edx
 8061b5b:	8b 15 08 43 06 08    	mov    edx,DWORD PTR ds:0x8064308
 8061b61:	89 50 08             	mov    DWORD PTR [eax+0x8],edx
 8061b64:	8b 15 0c 43 06 08    	mov    edx,DWORD PTR ds:0x806430c
 8061b6a:	89 50 0c             	mov    DWORD PTR [eax+0xc],edx
 8061b6d:	c7 05 34 d4 40 08 60 	mov    DWORD PTR ds:0x840d434,0x860d460
 8061b74:	d4 60 08 
 8061b77:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 8061b7e:	8b 15 10 43 06 08    	mov    edx,DWORD PTR ds:0x8064310
 8061b84:	89 10                	mov    DWORD PTR [eax],edx
 8061b86:	8b 15 14 43 06 08    	mov    edx,DWORD PTR ds:0x8064314
 8061b8c:	89 50 04             	mov    DWORD PTR [eax+0x4],edx
 8061b8f:	8b 15 18 43 06 08    	mov    edx,DWORD PTR ds:0x8064318
 8061b95:	89 50 08             	mov    DWORD PTR [eax+0x8],edx
 8061b98:	c7 05 34 d4 40 08 6c 	mov    DWORD PTR ds:0x840d434,0x860d46c
 8061b9f:	d4 60 08 
 8061ba2:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 8061ba9:	8b 15 20 43 06 08    	mov    edx,DWORD PTR ds:0x8064320
 8061baf:	89 10                	mov    DWORD PTR [eax],edx
 8061bb1:	8b 15 24 43 06 08    	mov    edx,DWORD PTR ds:0x8064324
 8061bb7:	89 50 04             	mov    DWORD PTR [eax+0x4],edx
 8061bba:	8b 15 28 43 06 08    	mov    edx,DWORD PTR ds:0x8064328
 8061bc0:	89 50 08             	mov    DWORD PTR [eax+0x8],edx
 8061bc3:	8b 15 2c 43 06 08    	mov    edx,DWORD PTR ds:0x806432c
 8061bc9:	89 50 0c             	mov    DWORD PTR [eax+0xc],edx
 8061bcc:	8b 15 30 43 06 08    	mov    edx,DWORD PTR ds:0x8064330
 8061bd2:	89 50 10             	mov    DWORD PTR [eax+0x10],edx
 8061bd5:	8b 15 34 43 06 08    	mov    edx,DWORD PTR ds:0x8064334
 8061bdb:	89 50 14             	mov    DWORD PTR [eax+0x14],edx
 8061bde:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 8061be3:	8b 04 85 10 d4 40 08 	mov    eax,DWORD PTR [eax*4+0x840d410]
 8061bea:	c7 00 00 00 00 00    	mov    DWORD PTR [eax],0x0
 8061bf0:	b8 b6 41 06 08       	mov    eax,0x80641b6
 8061bf5:	a3 0c 43 06 08       	mov    ds:0x806430c,eax
 8061bfa:	a1 0c 43 06 08       	mov    eax,ds:0x806430c
 8061bff:	89 c0                	mov    eax,eax
 8061c01:	a3 d0 d3 20 08       	mov    ds:0x820d3d0,eax
 8061c06:	b8 f0 d3 40 08       	mov    eax,0x840d3f0
 8061c0b:	8b 15 18 d4 40 08    	mov    edx,DWORD PTR ds:0x840d418
 8061c11:	a3 34 d4 40 08       	mov    ds:0x840d434,eax
 8061c16:	8b 04 95 30 d4 40 08 	mov    eax,DWORD PTR [edx*4+0x840d430]
 8061c1d:	8b 15 f0 d3 40 08    	mov    edx,DWORD PTR ds:0x840d3f0
 8061c23:	8b 92 98 ff df ff    	mov    edx,DWORD PTR [edx-0x200068]
 8061c29:	89 10                	mov    DWORD PTR [eax],edx
 8061c2b:	a1 f0 d3 40 08       	mov    eax,ds:0x840d3f0
 8061c30:	8b 15 18 d4 40 08    	mov    edx,DWORD PTR ds:0x840d418
 8061c36:	a3 34 d4 40 08       	mov    ds:0x840d434,eax
 8061c3b:	8b 04 95 30 d4 40 08 	mov    eax,DWORD PTR [edx*4+0x840d430]
 8061c42:	8b 15 d0 d3 20 08    	mov    edx,DWORD PTR ds:0x820d3d0
 8061c48:	89 10                	mov    DWORD PTR [eax],edx
 8061c4a:	b8 4a 1d 06 88       	mov    eax,0x88061d4a
 8061c4f:	a3 b0 d2 20 08       	mov    ds:0x820d2b0,eax
 8061c54:	c7 05 b4 d2 20 08 00 	mov    DWORD PTR ds:0x820d2b4,0x80000000
 8061c5b:	00 00 80 
 8061c5e:	b8 00 00 00 00       	mov    eax,0x0
 8061c63:	b9 00 00 00 00       	mov    ecx,0x0
 8061c68:	c7 05 c0 d2 20 08 00 	mov    DWORD PTR ds:0x820d2c0,0x0
 8061c6f:	00 00 00 
 8061c72:	66 a1 b0 d2 20 08    	mov    ax,ds:0x820d2b0
 8061c78:	66 8b 0d b4 d2 20 08 	mov    cx,WORD PTR ds:0x820d2b4
 8061c7f:	8b 14 85 f0 81 07 08 	mov    edx,DWORD PTR [eax*4+0x80781f0]
 8061c86:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 8061c89:	66 8b 0d c2 d2 20 08 	mov    cx,WORD PTR ds:0x820d2c2
 8061c90:	8b 14 95 f0 81 07 08 	mov    edx,DWORD PTR [edx*4+0x80781f0]
 8061c97:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 8061c9a:	66 89 15 b8 d2 20 08 	mov    WORD PTR ds:0x820d2b8,dx
 8061ca1:	89 15 c0 d2 20 08    	mov    DWORD PTR ds:0x820d2c0,edx
 8061ca7:	66 a1 b2 d2 20 08    	mov    ax,ds:0x820d2b2
 8061cad:	66 8b 0d b6 d2 20 08 	mov    cx,WORD PTR ds:0x820d2b6
 8061cb4:	8b 14 85 f0 81 07 08 	mov    edx,DWORD PTR [eax*4+0x80781f0]
 8061cbb:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 8061cbe:	66 8b 0d c2 d2 20 08 	mov    cx,WORD PTR ds:0x820d2c2
 8061cc5:	8b 14 95 f0 81 07 08 	mov    edx,DWORD PTR [edx*4+0x80781f0]
 8061ccc:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 8061ccf:	66 89 15 ba d2 20 08 	mov    WORD PTR ds:0x820d2ba,dx
 8061cd6:	89 15 c0 d2 20 08    	mov    DWORD PTR ds:0x820d2c0,edx
 8061cdc:	a1 b8 d2 20 08       	mov    eax,ds:0x820d2b8
 8061ce1:	89 c0                	mov    eax,eax
 8061ce3:	a3 d0 d3 20 08       	mov    ds:0x820d3d0,eax
 8061ce8:	b8 f0 d3 40 08       	mov    eax,0x840d3f0
 8061ced:	8b 15 18 d4 40 08    	mov    edx,DWORD PTR ds:0x840d418
 8061cf3:	a3 34 d4 40 08       	mov    ds:0x840d434,eax
 8061cf8:	8b 04 95 30 d4 40 08 	mov    eax,DWORD PTR [edx*4+0x840d430]
 8061cff:	8b 15 f0 d3 40 08    	mov    edx,DWORD PTR ds:0x840d3f0
 8061d05:	8b 92 98 ff df ff    	mov    edx,DWORD PTR [edx-0x200068]
 8061d0b:	89 10                	mov    DWORD PTR [eax],edx
 8061d0d:	a1 f0 d3 40 08       	mov    eax,ds:0x840d3f0
 8061d12:	8b 15 18 d4 40 08    	mov    edx,DWORD PTR ds:0x840d418
 8061d18:	a3 34 d4 40 08       	mov    ds:0x840d434,eax
 8061d1d:	8b 04 95 30 d4 40 08 	mov    eax,DWORD PTR [edx*4+0x840d430]
 8061d24:	8b 15 d0 d3 20 08    	mov    edx,DWORD PTR ds:0x820d3d0
 8061d2a:	89 10                	mov    DWORD PTR [eax],edx
 8061d2c:	8b 25 f0 d3 40 08    	mov    esp,DWORD PTR ds:0x840d3f0
 8061d32:	c7 05 94 d4 60 08 50 	mov    DWORD PTR ds:0x860d494,0x8049050
 8061d39:	90 04 08 
 8061d3c:	a1 18 d4 40 08       	mov    eax,ds:0x840d418
 8061d41:	8b 04 85 98 d4 60 08 	mov    eax,DWORD PTR [eax*4+0x860d498]
 8061d48:	8b 00                	mov    eax,DWORD PTR [eax]
 8061d4a:	a3 00 43 06 08       	mov    ds:0x8064300,eax
 8061d4f:	a1 f0 d3 40 08       	mov    eax,ds:0x840d3f0
 8061d54:	8b 10                	mov    edx,DWORD PTR [eax]
 8061d56:	89 15 d0 d3 20 08    	mov    DWORD PTR ds:0x820d3d0,edx
 8061d5c:	b8 f0 d3 40 08       	mov    eax,0x840d3f0
 8061d61:	8b 15 18 d4 40 08    	mov    edx,DWORD PTR ds:0x840d418
 8061d67:	a3 34 d4 40 08       	mov    ds:0x840d434,eax
 8061d6c:	8b 04 95 30 d4 40 08 	mov    eax,DWORD PTR [edx*4+0x840d430]
 8061d73:	8b 15 f0 d3 40 08    	mov    edx,DWORD PTR ds:0x840d3f0
 8061d79:	8b 92 a0 ff df ff    	mov    edx,DWORD PTR [edx-0x200060]
 8061d7f:	89 10                	mov    DWORD PTR [eax],edx
 8061d81:	8b 15 d0 d3 20 08    	mov    edx,DWORD PTR ds:0x820d3d0
 8061d87:	89 d0                	mov    eax,edx
 8061d89:	a1 f0 d3 40 08       	mov    eax,ds:0x840d3f0
 8061d8e:	8b 80 a0 ff df ff    	mov    eax,DWORD PTR [eax-0x200060]
 8061d94:	a3 d0 d3 20 08       	mov    ds:0x820d3d0,eax
 8061d99:	b8 f0 d3 40 08       	mov    eax,0x840d3f0
 8061d9e:	8b 15 18 d4 40 08    	mov    edx,DWORD PTR ds:0x840d418
 8061da4:	a3 34 d4 40 08       	mov    ds:0x840d434,eax
 8061da9:	8b 04 95 30 d4 40 08 	mov    eax,DWORD PTR [edx*4+0x840d430]
 8061db0:	8b 15 d0 d3 20 08    	mov    edx,DWORD PTR ds:0x820d3d0
 8061db6:	89 10                	mov    DWORD PTR [eax],edx
 8061db8:	b8 70 22 06 88       	mov    eax,0x88062270
 8061dbd:	a3 c0 d3 20 08       	mov    ds:0x820d3c0,eax
 8061dc2:	a1 18 d4 40 08       	mov    eax,ds:0x840d418
 8061dc7:	8b 04 85 20 d4 40 08 	mov    eax,DWORD PTR [eax*4+0x840d420]
 8061dce:	8b 15 c0 d3 20 08    	mov    edx,DWORD PTR ds:0x820d3c0
 8061dd4:	89 10                	mov    DWORD PTR [eax],edx
 8061dd6:	8b 0d 18 d4 40 08    	mov    ecx,DWORD PTR ds:0x840d418
 8061ddc:	c7 05 34 d4 40 08 50 	mov    DWORD PTR ds:0x840d434,0x860d450
 8061de3:	d4 60 08 
 8061de6:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 8061ded:	8b 15 00 43 06 08    	mov    edx,DWORD PTR ds:0x8064300
 8061df3:	89 10                	mov    DWORD PTR [eax],edx
 8061df5:	8b 15 04 43 06 08    	mov    edx,DWORD PTR ds:0x8064304
 8061dfb:	89 50 04             	mov    DWORD PTR [eax+0x4],edx
 8061dfe:	8b 15 08 43 06 08    	mov    edx,DWORD PTR ds:0x8064308
 8061e04:	89 50 08             	mov    DWORD PTR [eax+0x8],edx
 8061e07:	8b 15 0c 43 06 08    	mov    edx,DWORD PTR ds:0x806430c
 8061e0d:	89 50 0c             	mov    DWORD PTR [eax+0xc],edx
 8061e10:	c7 05 34 d4 40 08 60 	mov    DWORD PTR ds:0x840d434,0x860d460
 8061e17:	d4 60 08 
 8061e1a:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 8061e21:	8b 15 10 43 06 08    	mov    edx,DWORD PTR ds:0x8064310
 8061e27:	89 10                	mov    DWORD PTR [eax],edx
 8061e29:	8b 15 14 43 06 08    	mov    edx,DWORD PTR ds:0x8064314
 8061e2f:	89 50 04             	mov    DWORD PTR [eax+0x4],edx
 8061e32:	8b 15 18 43 06 08    	mov    edx,DWORD PTR ds:0x8064318
 8061e38:	89 50 08             	mov    DWORD PTR [eax+0x8],edx
 8061e3b:	c7 05 34 d4 40 08 6c 	mov    DWORD PTR ds:0x840d434,0x860d46c
 8061e42:	d4 60 08 
 8061e45:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 8061e4c:	8b 15 20 43 06 08    	mov    edx,DWORD PTR ds:0x8064320
 8061e52:	89 10                	mov    DWORD PTR [eax],edx
 8061e54:	8b 15 24 43 06 08    	mov    edx,DWORD PTR ds:0x8064324
 8061e5a:	89 50 04             	mov    DWORD PTR [eax+0x4],edx
 8061e5d:	8b 15 28 43 06 08    	mov    edx,DWORD PTR ds:0x8064328
 8061e63:	89 50 08             	mov    DWORD PTR [eax+0x8],edx
 8061e66:	8b 15 2c 43 06 08    	mov    edx,DWORD PTR ds:0x806432c
 8061e6c:	89 50 0c             	mov    DWORD PTR [eax+0xc],edx
 8061e6f:	8b 15 30 43 06 08    	mov    edx,DWORD PTR ds:0x8064330
 8061e75:	89 50 10             	mov    DWORD PTR [eax+0x10],edx
 8061e78:	8b 15 34 43 06 08    	mov    edx,DWORD PTR ds:0x8064334
 8061e7e:	89 50 14             	mov    DWORD PTR [eax+0x14],edx
 8061e81:	a1 18 d4 40 08       	mov    eax,ds:0x840d418
 8061e86:	8b 04 85 10 d4 40 08 	mov    eax,DWORD PTR [eax*4+0x840d410]
 8061e8d:	c7 00 00 00 00 00    	mov    DWORD PTR [eax],0x0
 8061e93:	a1 28 d4 40 08       	mov    eax,ds:0x840d428
 8061e98:	ba 93 1e 06 88       	mov    edx,0x88061e93
 8061e9d:	a3 b0 d2 20 08       	mov    ds:0x820d2b0,eax
 8061ea2:	89 15 b4 d2 20 08    	mov    DWORD PTR ds:0x820d2b4,edx
 8061ea8:	b8 00 00 00 00       	mov    eax,0x0
 8061ead:	b9 00 00 00 00       	mov    ecx,0x0
 8061eb2:	ba 00 00 00 00       	mov    edx,0x0
 8061eb7:	a0 b0 d2 20 08       	mov    al,ds:0x820d2b0
 8061ebc:	8b 0c 85 c0 78 06 08 	mov    ecx,DWORD PTR [eax*4+0x80678c0]
 8061ec3:	8a 15 b4 d2 20 08    	mov    dl,BYTE PTR ds:0x820d2b4
 8061ec9:	8a 14 11             	mov    dl,BYTE PTR [ecx+edx*1]
 8061ecc:	89 15 a0 d2 20 08    	mov    DWORD PTR ds:0x820d2a0,edx
 8061ed2:	a0 b1 d2 20 08       	mov    al,ds:0x820d2b1
 8061ed7:	8b 0c 85 c0 78 06 08 	mov    ecx,DWORD PTR [eax*4+0x80678c0]
 8061ede:	8a 15 b5 d2 20 08    	mov    dl,BYTE PTR ds:0x820d2b5
 8061ee4:	8a 14 11             	mov    dl,BYTE PTR [ecx+edx*1]
 8061ee7:	89 15 a4 d2 20 08    	mov    DWORD PTR ds:0x820d2a4,edx
 8061eed:	a0 b2 d2 20 08       	mov    al,ds:0x820d2b2
 8061ef2:	8b 0c 85 c0 78 06 08 	mov    ecx,DWORD PTR [eax*4+0x80678c0]
 8061ef9:	8a 15 b6 d2 20 08    	mov    dl,BYTE PTR ds:0x820d2b6
 8061eff:	8a 14 11             	mov    dl,BYTE PTR [ecx+edx*1]
 8061f02:	89 15 a8 d2 20 08    	mov    DWORD PTR ds:0x820d2a8,edx
 8061f08:	a0 b3 d2 20 08       	mov    al,ds:0x820d2b3
 8061f0d:	8b 0c 85 c0 78 06 08 	mov    ecx,DWORD PTR [eax*4+0x80678c0]
 8061f14:	8a 15 b7 d2 20 08    	mov    dl,BYTE PTR ds:0x820d2b7
 8061f1a:	8a 14 11             	mov    dl,BYTE PTR [ecx+edx*1]
 8061f1d:	89 15 ac d2 20 08    	mov    DWORD PTR ds:0x820d2ac,edx
 8061f23:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 8061f28:	8b 15 a4 d2 20 08    	mov    edx,DWORD PTR ds:0x820d2a4
 8061f2e:	8b 04 85 60 43 06 08 	mov    eax,DWORD PTR [eax*4+0x8064360]
 8061f35:	8b 04 90             	mov    eax,DWORD PTR [eax+edx*4]
 8061f38:	a3 a0 d2 20 08       	mov    ds:0x820d2a0,eax
 8061f3d:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 8061f42:	8b 15 a8 d2 20 08    	mov    edx,DWORD PTR ds:0x820d2a8
 8061f48:	8b 04 85 60 43 06 08 	mov    eax,DWORD PTR [eax*4+0x8064360]
 8061f4f:	8b 04 90             	mov    eax,DWORD PTR [eax+edx*4]
 8061f52:	a3 a0 d2 20 08       	mov    ds:0x820d2a0,eax
 8061f57:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 8061f5c:	8b 15 ac d2 20 08    	mov    edx,DWORD PTR ds:0x820d2ac
 8061f62:	8b 04 85 60 43 06 08 	mov    eax,DWORD PTR [eax*4+0x8064360]
 8061f69:	8b 04 90             	mov    eax,DWORD PTR [eax+edx*4]
 8061f6c:	a3 a0 d2 20 08       	mov    ds:0x820d2a0,eax
 8061f71:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 8061f76:	a3 a0 d2 20 08       	mov    ds:0x820d2a0,eax
 8061f7b:	8b 0d a0 d2 20 08    	mov    ecx,DWORD PTR ds:0x820d2a0
 8061f81:	c7 05 34 d4 40 08 00 	mov    DWORD PTR ds:0x840d434,0x8064300
 8061f88:	43 06 08 
 8061f8b:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 8061f92:	8b 15 50 d4 60 08    	mov    edx,DWORD PTR ds:0x860d450
 8061f98:	89 10                	mov    DWORD PTR [eax],edx
 8061f9a:	c7 05 34 d4 40 08 04 	mov    DWORD PTR ds:0x840d434,0x8064304
 8061fa1:	43 06 08 
 8061fa4:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 8061fab:	8b 15 54 d4 60 08    	mov    edx,DWORD PTR ds:0x860d454
 8061fb1:	89 10                	mov    DWORD PTR [eax],edx
 8061fb3:	c7 05 34 d4 40 08 08 	mov    DWORD PTR ds:0x840d434,0x8064308
 8061fba:	43 06 08 
 8061fbd:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 8061fc4:	8b 15 58 d4 60 08    	mov    edx,DWORD PTR ds:0x860d458
 8061fca:	89 10                	mov    DWORD PTR [eax],edx
 8061fcc:	c7 05 34 d4 40 08 0c 	mov    DWORD PTR ds:0x840d434,0x806430c
 8061fd3:	43 06 08 
 8061fd6:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 8061fdd:	8b 15 5c d4 60 08    	mov    edx,DWORD PTR ds:0x860d45c
 8061fe3:	89 10                	mov    DWORD PTR [eax],edx
 8061fe5:	c7 05 34 d4 40 08 10 	mov    DWORD PTR ds:0x840d434,0x8064310
 8061fec:	43 06 08 
 8061fef:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 8061ff6:	8b 15 60 d4 60 08    	mov    edx,DWORD PTR ds:0x860d460
 8061ffc:	89 10                	mov    DWORD PTR [eax],edx
 8061ffe:	c7 05 34 d4 40 08 14 	mov    DWORD PTR ds:0x840d434,0x8064314
 8062005:	43 06 08 
 8062008:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 806200f:	8b 15 64 d4 60 08    	mov    edx,DWORD PTR ds:0x860d464
 8062015:	89 10                	mov    DWORD PTR [eax],edx
 8062017:	c7 05 34 d4 40 08 18 	mov    DWORD PTR ds:0x840d434,0x8064318
 806201e:	43 06 08 
 8062021:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 8062028:	8b 15 68 d4 60 08    	mov    edx,DWORD PTR ds:0x860d468
 806202e:	89 10                	mov    DWORD PTR [eax],edx
 8062030:	c7 05 34 d4 40 08 20 	mov    DWORD PTR ds:0x840d434,0x8064320
 8062037:	43 06 08 
 806203a:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 8062041:	8b 15 6c d4 60 08    	mov    edx,DWORD PTR ds:0x860d46c
 8062047:	89 10                	mov    DWORD PTR [eax],edx
 8062049:	8b 15 70 d4 60 08    	mov    edx,DWORD PTR ds:0x860d470
 806204f:	89 50 04             	mov    DWORD PTR [eax+0x4],edx
 8062052:	c7 05 34 d4 40 08 28 	mov    DWORD PTR ds:0x840d434,0x8064328
 8062059:	43 06 08 
 806205c:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 8062063:	8b 15 74 d4 60 08    	mov    edx,DWORD PTR ds:0x860d474
 8062069:	89 10                	mov    DWORD PTR [eax],edx
 806206b:	8b 15 78 d4 60 08    	mov    edx,DWORD PTR ds:0x860d478
 8062071:	89 50 04             	mov    DWORD PTR [eax+0x4],edx
 8062074:	c7 05 34 d4 40 08 30 	mov    DWORD PTR ds:0x840d434,0x8064330
 806207b:	43 06 08 
 806207e:	8b 04 8d 30 d4 40 08 	mov    eax,DWORD PTR [ecx*4+0x840d430]
 8062085:	8b 15 7c d4 60 08    	mov    edx,DWORD PTR ds:0x860d47c
 806208b:	89 10                	mov    DWORD PTR [eax],edx
 806208d:	8b 15 80 d4 60 08    	mov    edx,DWORD PTR ds:0x860d480
 8062093:	89 50 04             	mov    DWORD PTR [eax+0x4],edx
 8062096:	a1 a0 d2 20 08       	mov    eax,ds:0x820d2a0
 806209b:	8b 04 85 10 d4 40 08 	mov    eax,DWORD PTR [eax*4+0x840d410]
 80620a2:	c7 00 01 00 00 00    	mov    DWORD PTR [eax],0x1
 80620a8:	b8 e3 41 06 08       	mov    eax,0x80641e3
 80620ad:	a3 0c 43 06 08       	mov    ds:0x806430c,eax
 80620b2:	a1 0c 43 06 08       	mov    eax,ds:0x806430c
 80620b7:	89 c0                	mov    eax,eax
 80620b9:	a3 d0 d3 20 08       	mov    ds:0x820d3d0,eax
 80620be:	b8 f0 d3 40 08       	mov    eax,0x840d3f0
 80620c3:	8b 15 18 d4 40 08    	mov    edx,DWORD PTR ds:0x840d418
 80620c9:	a3 34 d4 40 08       	mov    ds:0x840d434,eax
 80620ce:	8b 04 95 30 d4 40 08 	mov    eax,DWORD PTR [edx*4+0x840d430]
 80620d5:	8b 15 f0 d3 40 08    	mov    edx,DWORD PTR ds:0x840d3f0
 80620db:	8b 92 98 ff df ff    	mov    edx,DWORD PTR [edx-0x200068]
 80620e1:	89 10                	mov    DWORD PTR [eax],edx
 80620e3:	a1 f0 d3 40 08       	mov    eax,ds:0x840d3f0
 80620e8:	8b 15 18 d4 40 08    	mov    edx,DWORD PTR ds:0x840d418
 80620ee:	a3 34 d4 40 08       	mov    ds:0x840d434,eax
 80620f3:	8b 04 95 30 d4 40 08 	mov    eax,DWORD PTR [edx*4+0x840d430]
 80620fa:	8b 15 d0 d3 20 08    	mov    edx,DWORD PTR ds:0x820d3d0
 8062100:	89 10                	mov    DWORD PTR [eax],edx
 8062102:	b8 02 22 06 88       	mov    eax,0x88062202
 8062107:	a3 b0 d2 20 08       	mov    ds:0x820d2b0,eax
 806210c:	c7 05 b4 d2 20 08 00 	mov    DWORD PTR ds:0x820d2b4,0x80000000
 8062113:	00 00 80 
 8062116:	b8 00 00 00 00       	mov    eax,0x0
 806211b:	b9 00 00 00 00       	mov    ecx,0x0
 8062120:	c7 05 c0 d2 20 08 00 	mov    DWORD PTR ds:0x820d2c0,0x0
 8062127:	00 00 00 
 806212a:	66 a1 b0 d2 20 08    	mov    ax,ds:0x820d2b0
 8062130:	66 8b 0d b4 d2 20 08 	mov    cx,WORD PTR ds:0x820d2b4
 8062137:	8b 14 85 f0 81 07 08 	mov    edx,DWORD PTR [eax*4+0x80781f0]
 806213e:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 8062141:	66 8b 0d c2 d2 20 08 	mov    cx,WORD PTR ds:0x820d2c2
 8062148:	8b 14 95 f0 81 07 08 	mov    edx,DWORD PTR [edx*4+0x80781f0]
 806214f:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 8062152:	66 89 15 b8 d2 20 08 	mov    WORD PTR ds:0x820d2b8,dx
 8062159:	89 15 c0 d2 20 08    	mov    DWORD PTR ds:0x820d2c0,edx
 806215f:	66 a1 b2 d2 20 08    	mov    ax,ds:0x820d2b2
 8062165:	66 8b 0d b6 d2 20 08 	mov    cx,WORD PTR ds:0x820d2b6
 806216c:	8b 14 85 f0 81 07 08 	mov    edx,DWORD PTR [eax*4+0x80781f0]
 8062173:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 8062176:	66 8b 0d c2 d2 20 08 	mov    cx,WORD PTR ds:0x820d2c2
 806217d:	8b 14 95 f0 81 07 08 	mov    edx,DWORD PTR [edx*4+0x80781f0]
 8062184:	8b 14 8a             	mov    edx,DWORD PTR [edx+ecx*4]
 8062187:	66 89 15 ba d2 20 08 	mov    WORD PTR ds:0x820d2ba,dx
 806218e:	89 15 c0 d2 20 08    	mov    DWORD PTR ds:0x820d2c0,edx
 8062194:	a1 b8 d2 20 08       	mov    eax,ds:0x820d2b8
 8062199:	89 c0                	mov    eax,eax
 806219b:	a3 d0 d3 20 08       	mov    ds:0x820d3d0,eax
 80621a0:	b8 f0 d3 40 08       	mov    eax,0x840d3f0
 80621a5:	8b 15 18 d4 40 08    	mov    edx,DWORD PTR ds:0x840d418
 80621ab:	a3 34 d4 40 08       	mov    ds:0x840d434,eax
 80621b0:	8b 04 95 30 d4 40 08 	mov    eax,DWORD PTR [edx*4+0x840d430]
 80621b7:	8b 15 f0 d3 40 08    	mov    edx,DWORD PTR ds:0x840d3f0
 80621bd:	8b 92 98 ff df ff    	mov    edx,DWORD PTR [edx-0x200068]
 80621c3:	89 10                	mov    DWORD PTR [eax],edx
 80621c5:	a1 f0 d3 40 08       	mov    eax,ds:0x840d3f0
 80621ca:	8b 15 18 d4 40 08    	mov    edx,DWORD PTR ds:0x840d418
 80621d0:	a3 34 d4 40 08       	mov    ds:0x840d434,eax
 80621d5:	8b 04 95 30 d4 40 08 	mov    eax,DWORD PTR [edx*4+0x840d430]
 80621dc:	8b 15 d0 d3 20 08    	mov    edx,DWORD PTR ds:0x820d3d0
 80621e2:	89 10                	mov    DWORD PTR [eax],edx
 80621e4:	8b 25 f0 d3 40 08    	mov    esp,DWORD PTR ds:0x840d3f0
 80621ea:	c7 05 94 d4 60 08 50 	mov    DWORD PTR ds:0x860d494,0x8049050
 80621f1:	90 04 08 
 80621f4:	a1 18 d4 40 08       	mov    eax,ds:0x840d418
 80621f9:	8b 04 85 98 d4 60 08 	mov    eax,DWORD PTR [eax*4+0x860d498]
 8062200:	8b 00                	mov    eax,DWORD PTR [eax]
 8062202:	a3 00 43 06 08       	mov    ds:0x8064300,eax
 8062207:	a1 f0 d3 40 08       	mov    eax,ds:0x840d3f0
 806220c:	8b 10                	mov    edx,DWORD PTR [eax]
 806220e:	89 15 d0 d3 20 08    	mov    DWORD PTR ds:0x820d3d0,edx
 8062214:	b8 f0 d3 40 08       	mov    eax,0x840d3f0
 8062219:	8b 15 18 d4 40 08    	mov    edx,DWORD PTR ds:0x840d418
 806221f:	a3 34 d4 40 08       	mov    ds:0x840d434,eax
 8062224:	8b 04 95 30 d4 40 08 	mov    eax,DWORD PTR [edx*4+0x840d430]
 806222b:	8b 15 f0 d3 40 08    	mov    edx,DWORD PTR ds:0x840d3f0
 8062231:	8b 92 a0 ff df ff    	mov    edx,DWORD PTR [edx-0x200060]
 8062237:	89 10                	mov    DWORD PTR [eax],edx
 8062239:	8b 15 d0 d3 20 08    	mov    edx,DWORD PTR ds:0x820d3d0
 806223f:	89 d0                	mov    eax,edx
 8062241:	a1 f0 d3 40 08       	mov    eax,ds:0x840d3f0
 8062246:	8b 80 a0 ff df ff    	mov    eax,DWORD PTR [eax-0x200060]
 806224c:	a3 d0 d3 20 08       	mov    ds:0x820d3d0,eax
 8062251:	b8 f0 d3 40 08       	mov    eax,0x840d3f0
 8062256:	8b 15 18 d4 40 08    	mov    edx,DWORD PTR ds:0x840d418
 806225c:	a3 34 d4 40 08       	mov    ds:0x840d434,eax
 8062261:	8b 04 95 30 d4 40 08 	mov    eax,DWORD PTR [edx*4+0x840d430]
 8062268:	8b 15 d0 d3 20 08    	mov    edx,DWORD PTR ds:0x820d3d0
 806226e:	89 10                	mov    DWORD PTR [eax],edx
 8062270:	a1 28 d4 40 08       	mov    eax,ds:0x840d428
 8062275:	ba 70 22 06 88       	mov    edx,0x88062270
 806227a:	a3 b0 d2 20 08       	mov    ds:0x820d2b0,eax
 806227f:	89 15 b4 d2 20 08    	mov    DWORD PTR ds:0x820d2b4,edx
 8062285:	b8 00 00 00 00       	mov    eax,0x0
 806228a:	b9 00 00 00 00       	mov    ecx,0x0
 806228f:	ba 00 00 00 00       	mov    edx,0x0
 8062294:	a0 b0 d2 20 08       	mov    al,ds:0x820d2b0
 8062299:	8b 0c 85 c0 78 06 08 	mov    ecx,DWORD PTR [eax*4+0x80678c0]
 80622a0:	8a 15 b4 d2 20 08    	mov    dl,BYTE PTR ds:0x820d2b4
 80622a6:	8a 14 11             	mov    dl,BYTE PTR [ecx+edx*1]
 80622a9:	89 15 a0 d2 20 08    	mov    DWORD PTR ds:0x820d2a0,edx
 80622af:	a0 b1 d2 20 08       	mov    al,ds:0x820d2b1
 80622b4:	8b 0c 85 c0 78 06 08 	mov    ecx,DWORD PTR [eax*4+0x80678c0]
 80622bb:	8a 15 b5 d2 20 08    	mov    dl,BYTE PTR ds:0x820d2b5
 80622c1:	8a 14 11             	mov    dl,BYTE PTR [ecx+edx*1]
 80622c4:	89 15 a4 d2 20 08    	mov    DWORD PTR ds:0x820d2a4,edx
 80622ca:	a0 b2 d2 20 08       	mov    al,ds:0x820d2b2
 80622cf:	8b 0c 85 c0 78 06 08 	mov    ecx,DWORD PTR [eax*4+0x80678c0]
 80622d6:	8a 15 b6 d2 20 08    	mov    dl,BYTE PTR ds:0x820d2b6
 80622dc:	8a 14 11             	mov    dl,BYTE PTR [ecx+edx*1]
 80622df:	89 15 a8 d2 20 08    	mov    DWORD PTR ds:0x820d2a8,edx
 80622e5:	a0 b3 d2 20 08       	mov    al,ds:0x820d2b3
 80622ea:	8b 0c 85 c0 78 06 08 	mov    ecx,DWORD PTR [eax*4+0x80678c0]
 80622f1:	8a 15 b7 d2 20 08    	mov    dl,BYTE PTR ds:0x820d2b7
 80622f7:	8a 14 11             	mov    dl,BYTE PTR [ecx+edx*1]
 80622fa:	89 15 ac d2 20 08    	mov    DWORD PTR ds:0x820d2ac,edx
