// 给双面网格的两个半球分别积分短程环境遮蔽。输入、输出均按顶点排列。
// 不把发光、贴图或灯位写进遮蔽值，动画时跟随原顶点变换。
#include <cstdint>
#include <cmath>
#include <algorithm>
#include <atomic>
#include <cstdio>
#include <thread>
#include <vector>
#include <limits>
#include <cstdlib>
using namespace std;
struct Vec {
  float x,y,z;
  float operator[](int i) const{return i==0?x:i==1?y:z;}
  Vec operator-(Vec a) const{return {x-a.x,y-a.y,z-a.z};}
  Vec operator+(Vec a) const{return {x+a.x,y+a.y,z+a.z};}
  Vec operator*(float a) const{return {x*a,y*a,z*a};}
  float dot(Vec a) const{return x*a.x+y*a.y+z*a.z;}
  Vec cross(Vec a) const{return {y*a.z-z*a.y,z*a.x-x*a.z,x*a.y-y*a.x};}
  Vec unit() const {return *this*(1.f/sqrtf(max(1.e-12f,dot(*this))));}
};
struct Box {
  Vec lo={1.e9f,1.e9f,1.e9f},hi={-1.e9f,-1.e9f,-1.e9f};
  void add(Vec p){
    lo={min(lo.x,p.x),min(lo.y,p.y),min(lo.z,p.z)};
    hi={max(hi.x,p.x),max(hi.y,p.y),max(hi.z,p.z)};
  }
  bool hit(Vec o,Vec inv,float dist) const{
    float a=0,b=dist;
    for(int k=0;k<3;k++){
      float left=(lo[k]-o[k])*inv[k],right=(hi[k]-o[k])*inv[k];
      a=max(a,min(left,right));b=min(b,max(left,right));
    }
    return b>=a;
  }
};
struct Vert{Vec p,n;};
struct Tri{
  Vec p,e,f,center;
  bool hit(Vec o,Vec d,float minimum,float &best) const{
    const Vec h=d.cross(f);
    const float div=e.dot(h);
    if(fabsf(div)<1.e-12f)return false;
    const float den=1.f/div;
    const Vec s=o-p;
    float u=s.dot(h)*den;
    if(u<0||u>1)return false;
    const Vec r=s.cross(e);
    float v=d.dot(r)*den;
    if(v<0||v+u>1)return false;
    float t=f.dot(r)*den;
    if(t>minimum&&t<best){best=t;return true;}
    return false;
  }
};
struct Node : Box {int first=0, count=0,child=0,axis=0;};
struct Tree {
  vector<Node> nodes;
  vector<Tri> tris;
  void build(int idx,int a,int b){
    Node r;
    Box c;
    for(int i=a;i<b;i++){
      auto &p=tris[i];r.add(p.p);r.add(p.p+p.e);r.add(p.p+p.f);c.add(p.center);
    }
    if(b-a<=6){
      r.first=a;r.count=b-a;nodes[idx]=r;return;
    }
    const Vec d=c.hi-c.lo;
    const int k=d.x>=d.y&&d.x>=d.z?0:d.y>=d.z?1:2;
    float split=(c.lo[k]+c.hi[k])*.5f;
    int m=partition(tris.begin()+a,tris.begin()+b,[k,split](const Tri &t){return t.center[k]<split;})-tris.begin();
    if(min(m-a,b-m)<(b-a)/10+1){
      m=(a+b)/2;
      nth_element(tris.begin()+a,tris.begin()+m,tris.begin()+b,[k](const Tri &l,const Tri &r){return l.center[k]<r.center[k];});
    }
    r.child=nodes.size();r.axis=k;nodes[idx]=r;
    nodes.resize(nodes.size()+2);
    build(r.child,a,m);build(r.child+1,m,b);
  }
  float cast(Vec o,Vec d,float dist,float bias) const{
    const auto recip=[](float v){return fabsf(v)<1.e-9f?copysignf(1.e9f,v):1.f/v;};
    const Vec inv={recip(d.x),recip(d.y),recip(d.z)};
    int stack[128]={0},n=1;
    float best=dist;
    while(n){
      auto &b=nodes[stack[--n]];
      if(!b.hit(o,inv,best))continue;
      if(b.count){
        for(int j=b.first;j<b.first+b.count;j++)tris[j].hit(o,d,bias,best);
      }else{
        bool q=d[b.axis]>=0;
        stack[n++]=b.child+q;stack[n++]=b.child+!q;
      }
    }
    return best;
  }
};
struct Index {uint32_t a,b,c;};
struct Channel {
  float a=0,b=0;
  Channel operator+(Channel v)const{return {a+v.a,b+v.b};}
  Channel operator*(float k)const{return {a*k,b*k};}
};
int main(int argc,char **argv){
  int samples=argc>1?atoi(argv[1]):64;
  int workers=argc>2?atoi(argv[2]):8;
  float radius=argc>3?atof(argv[3]):.3f;
  float eps=radius*.0013f;
  uint32_t count[2];
  if(fread(count,sizeof(uint32_t),2,stdin)!=2||!count[0]||!count[1])return 2;
  vector<Vert> v(count[0]);vector<Index> idx(count[1]);
  vector<Channel> result(v.size());
  if(fread(v.data(),sizeof(Vert),v.size(),stdin)!=v.size()||fread(idx.data(),sizeof(Index),idx.size(),stdin)!=idx.size())return 3;
  Tree tree;tree.tris.reserve(idx.size());
  for(auto i:idx){
    auto a=v[i.a].p,b=v[i.b].p,c=v[i.c].p;
    Vec cross=(b-a).cross(c-a);
    if(cross.dot(cross)>1.e-20f)tree.tris.push_back({a,b-a,c-a,(a+b+c)*(1.f/3.f)});
  }
  tree.nodes.resize(1);tree.build(0,0,tree.tris.size());
  vector<Vec> sampleset;
  for(int j=0;j<samples;j++){
    float rho=(.5f+j)/samples,phi=2.39996323f*j;
    sampleset.push_back({sqrtf(rho)*cosf(phi),sqrtf(rho)*sinf(phi),sqrtf(1-rho)});
  }
  atomic<uint32_t> job{0};
  auto work=[&](){
    for(;;){
      unsigned start=job.fetch_add(128);if(start>=v.size())break;
      for(uint32_t i=start;i<min(count[0],start+128u);i++){
        auto &vert=v[i];Vec N=vert.n.unit();
        if(N.dot(N)<.5f)continue;
        // 连续切平面，避免在参数化接缝形成条带。
        const float sign=copysignf(1.f,N.z),a=-1.f/(sign+N.z),b=N.x*N.y*a;
        Vec X={1+sign*N.x*N.x*a,sign*b,-sign*N.x},Y={b,sign+N.y*N.y*a,-N.y};
        for(int side=0;side<2;side++){
          Vec normal=N*(side?-1.f:1.f);
          Vec orig=vert.p+normal*eps;
          float sum=0;
          for(auto d:sampleset){
            Vec ray=X*d.x+Y*d.y+normal*d.z;
            float hit=tree.cast(orig,ray,radius,eps*.6f)/radius;
            sum+=(1.f-hit)*(1.f-hit*.55f);
          }
          (side?result[i].b:result[i].a)=sum/samples;
        }
      }
    }
  };
  vector<thread> f;
  for(int i=0;i<workers;i++)f.emplace_back(work);
  for(auto& t:f)t.join();
  // 只沿网格相邻且法线接近的边平滑微小采样误差，保留衣领和冠饰的折角。
  vector<Channel> accum(v.size());vector<float> wt(v.size());
  auto push=[&](uint32_t a,uint32_t b){
    Vec d=v[a].p-v[b].p;
    float u=max(0.f,v[a].n.dot(v[b].n));
    float w=powf(u,3)/(1.f+330.f*d.dot(d)/(radius*radius));
    accum[a]=accum[a]+result[b]*w;wt[a]+=w;
    accum[b]=accum[b]+result[a]*w;wt[b]+=w;
  };
  for(auto i:idx){push(i.a,i.b);push(i.b,i.c);push(i.c,i.a);}
  vector<uint8_t> bytes(v.size()*2);
  for(uint32_t i=0;i<v.size();i++){
    auto q=(result[i]*12.f+accum[i])*(255.f/(wt[i]+12.f));
    bytes[i*2]=(uint8_t)lroundf(max(0.f,min(255.f,q.a)));
    bytes[i*2+1]=(uint8_t)lroundf(max(0.f,min(255.f,q.b)));
  }
  return fwrite(bytes.data(),1,bytes.size(),stdout)!=bytes.size();
}
