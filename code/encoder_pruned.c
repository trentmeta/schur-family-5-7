/* Exact reachability-pruned symbolic encoder. Same var numbering as
   schur-families code/encoder.c; emits subset: Ptrans only x in Reach_c[j-1],
   Pforbid only x in Reach_c[j]. Unreachable P vars set false extends model. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static int S_,T_,B_,J_,M_,NE,CMAX; static int *ea,*eb,*eidx;
static FILE*out; static long long emitted;
static int idxof(int a,int b){ if(a<0||a>M_||b<-B_||b>B_)return -1; return eidx[a*(2*B_+1)+(b+B_)]; }
static int colid(int i,int c){return 1+i*3+(c-1);}
static int rid(int i,int j,int e){int off=i==1?0:S_-1; return 1+3*NE+(off+j-1)*NE+e;}
static int pid(int c,int j,int e){int pb=1+3*NE+((S_-1)+(T_-1))*NE; return pb+((c-1)*(J_+1)+j)*NE+e;}
static void cl2(int a,int b){fprintf(out,"%d %d 0\n",a,b);emitted++;}
static void cl3(int a,int b,int c){fprintf(out,"%d %d %d 0\n",a,b,c);emitted++;}
int main(int argc,char**argv){
 if(argc!=6){fprintf(stderr,"s t B J outfile\n");return 2;}
 S_=atoi(argv[1]);T_=atoi(argv[2]);B_=atoi(argv[3]);J_=atoi(argv[4]);
 M_=S_*T_-T_-1; CMAX=B_<M_?B_:M_;
 eidx=malloc(sizeof(int)*(M_+1)*(2*B_+1)); ea=malloc(sizeof(int)*(M_+1)*(2*B_+1)); eb=malloc(sizeof(int)*(M_+1)*(2*B_+1));
 NE=0; for(int a=0;a<=M_;a++)for(int b=-B_;b<=B_;b++){int k=!(a==0&&b<=0)&&!(a==M_&&b>=0); eidx[a*(2*B_+1)+(b+B_)]=k?NE:-1; if(k){ea[NE]=a;eb[NE]=b;NE++;}}
 /* reach[c][j][e] */
 unsigned char *reach=calloc((size_t)(CMAX+1)*(J_+1)*NE,1);
 #define R(c,j,e) reach[((size_t)(c)*(J_+1)+(j))*NE+(e)]
 for(int c=1;c<=CMAX;c++){ R(c,0,idxof(c,-c))=1;
   for(int j=1;j<=J_;j++) for(int x=0;x<NE;x++) if(R(c,j-1,x))
     for(int y=0;y<NE;y++){int z=idxof(ea[x]+ea[y],eb[x]+eb[y]-c); if(z>=0)R(c,j,z)=1;} }
 long long pair2=0; for(int e=0;e<NE;e++)for(int f=0;f<NE;f++) if(idxof(ea[e]+ea[f],eb[e]+eb[f])>=0)pair2++;
 long long clauses=4LL*NE+2LL*NE+((S_-2)+(T_-2))*pair2+2LL*NE+CMAX;
 for(int c=1;c<=CMAX;c++)for(int j=1;j<=J_;j++)for(int x=0;x<NE;x++)if(R(c,j-1,x))
   for(int y=0;y<NE;y++) if(idxof(ea[x]+ea[y],eb[x]+eb[y]-c)>=0)clauses++;
 for(int c=1;c<=CMAX;c++)for(int j=0;j<=J_;j++)for(int x=0;x<NE;x++)if(R(c,j,x))clauses++;
 long long vars=3LL*NE+((S_-1)+(T_-1))*NE+(long long)CMAX*(J_+1)*NE;
 out=fopen(argv[5],"w"); if(!out){perror("fopen");return 1;}
 setvbuf(out,NULL,_IOFBF,1<<20);
 fprintf(out,"p cnf %lld %lld\n",vars,clauses);
 for(int e=0;e<NE;e++){cl3(colid(e,1),colid(e,2),colid(e,3));cl2(-colid(e,1),-colid(e,2));cl2(-colid(e,1),-colid(e,3));cl2(-colid(e,2),-colid(e,3));}
 int ks[2]={S_,T_};
 for(int i=1;i<=2;i++)for(int e=0;e<NE;e++)cl2(-colid(e,i),rid(i,1,e));
 for(int i=1;i<=2;i++)for(int j=2;j<=ks[i-1]-1;j++)for(int e=0;e<NE;e++)for(int f=0;f<NE;f++){int g=idxof(ea[e]+ea[f],eb[e]+eb[f]); if(g>=0)cl3(-rid(i,j-1,e),-colid(f,i),rid(i,j,g));}
 for(int i=1;i<=2;i++)for(int e=0;e<NE;e++)cl2(-rid(i,ks[i-1]-1,e),-colid(e,i));
 for(int c=1;c<=CMAX;c++)cl2(-colid(idxof(0,c),3),pid(c,0,idxof(c,-c)));
 for(int c=1;c<=CMAX;c++)for(int j=1;j<=J_;j++)for(int x=0;x<NE;x++)if(R(c,j-1,x))
   for(int y=0;y<NE;y++){int z=idxof(ea[x]+ea[y],eb[x]+eb[y]-c); if(z>=0)cl3(-pid(c,j-1,x),-colid(y,3),pid(c,j,z));}
 for(int c=1;c<=CMAX;c++)for(int j=0;j<=J_;j++)for(int x=0;x<NE;x++)if(R(c,j,x))cl2(-pid(c,j,x),-colid(x,3));
 fclose(out);
 fprintf(stderr,"pruned s=%d t=%d B=%d J=%d M=%d |E|=%d vars=%lld clauses=%lld emitted=%lld\n",S_,T_,B_,J_,M_,NE,vars,clauses,emitted);
 return emitted!=clauses;
}
