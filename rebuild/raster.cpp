#include <algorithm>
#include <cmath>
#include <cstdint>

extern "C" void raster(const double *positions, const int *indices, int count,
                       uint8_t *out, int width, int height) {
    for (int i=0;i<count;++i) {
        const double *a=positions+3*indices[3*i];
        const double *b=positions+3*indices[3*i+1];
        const double *c=positions+3*indices[3*i+2];
        if (a[2]<=0 || b[2]<=0 || c[2]<=0) continue;
        const double *points[3]={a,b,c};
        int top=std::max(0,int(std::ceil(std::min({a[1],b[1],c[1]})-.5)));
        int bottom=std::min(height-1,int(std::floor(std::max({a[1],b[1],c[1]})-.5)));
        for (int y=top;y<=bottom;++y) {
            double intersections[3];
            int size=0;
            for(int j=0;j<3;++j) {
                const double *p=points[j], *q=points[(j+1)%3];
                if (p[1]>q[1]) std::swap(p,q);
                if (p[1]<=y+.5 && q[1]>y+.5)
                    intersections[size++]=p[0]+(q[0]-p[0])*(y+.5-p[1])/(q[1]-p[1]);
            }
            if (size<2) continue;
            const int start=std::max(0,int(std::ceil(std::min(intersections[0],intersections[1])-.5)));
            const int end=std::min(width-1,int(std::floor(std::max(intersections[0],intersections[1])-.5)));
            if (end>=start) std::fill(out+y*width+start,out+y*width+end+1,1);
        }
    }
}
