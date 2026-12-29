/*! Alea 1.0.1 and simplex-noise 4.0.3

Copyright (C) 2010 by Johannes Baagøe <baagoe@baagoe.org>

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in
all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN
THE SOFTWARE.
MIT License

Copyright (c) 2018 Jonas Wagner

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
*/
var U=Object.create;var T=Object.defineProperty;var W=Object.getOwnPropertyDescriptor;var B=Object.getOwnPropertyNames;var E=Object.getPrototypeOf,H=Object.prototype.hasOwnProperty;var I=(s,o)=>()=>{try{return o||s((o={exports:{}}).exports,o),o.exports}catch(t){throw o=0,t}};var J=(s,o,t,n)=>{if(o&&typeof o=="object"||typeof o=="function")for(let e of B(o))!H.call(s,e)&&e!==t&&T(s,e,{get:()=>o[e],enumerable:!(n=W(o,e))||n.enumerable});return s};var K=(s,o,t)=>(t=s!=null?U(E(s)):{},J(o||!s||!s.__esModule?T(t,"default",{value:s,enumerable:!0}):t,s));var Y=I((M,X)=>{(function(s,o){typeof M=="object"?X.exports=o():typeof define=="function"&&define.amd?define(o):s.Alea=o()})(M,function(){"use strict";return s.importState=function(t){var n=new s;return n.importState(t),n},s;function s(){return(function(t){var n=0,e=0,c=0,r=1;t.length==0&&(t=[+new Date]);var a=o();n=a(" "),e=a(" "),c=a(" ");for(var f=0;f<t.length;f++)n-=a(t[f]),n<0&&(n+=1),e-=a(t[f]),e<0&&(e+=1),c-=a(t[f]),c<0&&(c+=1);a=null;var i=function(){var l=2091639*n+r*23283064365386963e-26;return n=e,e=c,c=l-(r=l|0)};return i.next=i,i.uint32=function(){return i()*4294967296},i.fract53=function(){return i()+(i()*2097152|0)*11102230246251565e-32},i.version="Alea 0.9",i.args=t,i.exportState=function(){return[n,e,c,r]},i.importState=function(l){n=+l[0]||0,e=+l[1]||0,c=+l[2]||0,r=+l[3]||0},i})(Array.prototype.slice.call(arguments))}function o(){var t=4022871197,n=function(e){e=e.toString();for(var c=0;c<e.length;c++){t+=e.charCodeAt(c);var r=.02519603282416938*t;t=r>>>0,r-=t,r*=t,t=r>>>0,r-=t,t+=r*4294967296}return(t>>>0)*23283064365386963e-26};return n.version="Mash 0.9",n}})});var _=K(Y());var R=Math.sqrt(3),Z=Math.sqrt(5),L=.5*(R-1),A=(3-R)/6,tt=1/3,nt=1/6,ot=(Z-1)/4,et=(5-Z)/20,q=s=>Math.floor(s)|0,Q=new Float64Array([1,1,-1,1,1,-1,-1,-1,1,0,-1,0,1,0,-1,0,0,1,0,-1,0,1,0,-1]);function O(s=Math.random){let o=V(s),t=new Float64Array(o).map(e=>Q[e%12*2]),n=new Float64Array(o).map(e=>Q[e%12*2+1]);return function(c,r){let a=0,f=0,i=0,l=(c+r)*L,k=q(c+l),v=q(r+l),N=(k+v)*A,C=k-N,P=v-N,m=c-C,p=r-P,j,F;m>p?(j=1,F=0):(j=0,F=1);let z=m-j+A,G=p-F+A,S=m-1+2*A,h=p-1+2*A,b=k&255,D=v&255,y=.5-m*m-p*p;if(y>=0){let u=b+o[D],g=t[u],w=n[u];y*=y,a=y*y*(g*m+w*p)}let x=.5-z*z-G*G;if(x>=0){let u=b+j+o[D+F],g=t[u],w=n[u];x*=x,f=x*x*(g*z+w*G)}let d=.5-S*S-h*h;if(d>=0){let u=b+1+o[D+1],g=t[u],w=n[u];d*=d,i=d*d*(g*S+w*h)}return 70*(a+f+i)}}function V(s){let t=new Uint8Array(512);for(let n=0;n<512/2;n++)t[n]=n;for(let n=0;n<512/2-1;n++){let e=n+~~(s()*(256-n)),c=t[n];t[n]=t[e],t[e]=c}for(let n=256;n<512;n++)t[n]=t[n-256];return t}var export_Alea=_.default;export{export_Alea as Alea,O as createNoise2D};
