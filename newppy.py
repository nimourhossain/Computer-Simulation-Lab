# Requires: pip install pygame numpy pandas
import pygame, sys, numpy as np, pandas as pd, math

def simulate_queue(n, A, S):
    ti, Di, si, ci = np.zeros(n), np.zeros(n), np.zeros(n), np.zeros(n)
    ti[0] = A[0]
    for i in range(1, n): ti[i] = ti[i-1] + A[i]
    for i in range(n):
        Di[i] = max(0, ci[i-1]-ti[i]) if i>0 else 0
        si[i] = ti[i] + Di[i]; ci[i] = si[i] + S[i]
    avg_delay = np.mean(Di); total_idle = ci[-1]-ci[0]-np.sum(S)
    T_total = ci[-1]-ti[0]; T_i = [ci[k]-ti[k] for k in range(n)]
    q_n = sum(i*T_i[i] for i in range(n))/T_total; u_n = np.sum(S)/T_total
    df = pd.DataFrame({'Customer':[f"C-{i+1}" for i in range(n)],'Arrival':ti,'Delay':Di,
                       'Service':S,'ServiceStart':si,'Departure':ci})
    return df, avg_delay, total_idle, q_n, u_n

def draw_stick_figure(screen,x,y,scale=1,color=(18,18,18),sway=0):
    head_r=int(6*scale); body_h=14*scale; arm_len=10*scale; leg_len=12*scale
    pygame.draw.circle(screen,color,(int(x),int(y-body_h-head_r+2)),head_r,2)
    pygame.draw.line(screen,color,(x,int(y-body_h)),(x,int(y)),2)
    angle=sway*0.35; ax=arm_len*math.cos(angle); ay=arm_len*math.sin(angle)
    pygame.draw.line(screen,color,(x-int(ax),int(y-body_h+ay)),(x+int(ax),int(y-body_h-ay)),2)
    lx=leg_len*math.cos(-angle/2); ly=leg_len*math.sin(-angle/2)
    pygame.draw.line(screen,color,(x,int(y)),(int(x-lx/2),int(y+ly)),2)
    pygame.draw.line(screen,color,(x,int(y)),(int(x+lx/2),int(y+ly)),2)

def build_server_busy_array(df,resolution=0.1):
    t = np.arange(0,df['Departure'].max()+resolution,resolution)
    busy = np.array([any((df['ServiceStart']<=ti)&(df['Departure']>ti)) for ti in t])
    return t, busy

def run():
    try:
        n=int(input("Enter total customers: "))
        A=list(map(float,input(f"Enter {n} interarrival times: ").split(',')))
        S=list(map(float,input(f"Enter {n} service times: ").split(',')))
        if len(A)!=n or len(S)!=n: raise ValueError
    except: return

    df,avg_delay,total_idle,q_n,u_n=simulate_queue(n,A,S)
    print("\nCustomer Times:")
    for i,r in df.iterrows(): print(f"{r['Customer']}: Arrival={r['Arrival']:.2f}s Start={r['ServiceStart']:.2f}s Departure={r['Departure']:.2f}")
    print(f"Avg delay={avg_delay:.2f}s  Total idle={total_idle:.2f}s  Avg queue={q_n:.2f}  Util={u_n:.2f}")

    pygame.init(); WIN_W,WIN_H=1280,720
    screen=pygame.display.set_mode((WIN_W,WIN_H))
    pygame.display.set_caption("Single Server Queue Visualization")
    clock=pygame.time.Clock()
    F_SMALL=pygame.font.SysFont("Consolas",12); F_BOLD=pygame.font.SysFont("Arial",18,bold=True)
    F_TITLE=pygame.font.SysFont("Arial",20,bold=True); F_MONO=pygame.font.SysFont("Consolas",12)
    WHITE,BLACK,ORANGE,GREEN,BLUE,LIGHT_GRAY,GRID,IDLE=(255,255,255),(18,18,18),(255,165,0),(0,128,0),(0,110,220),(245,247,250),(230,230,230),(250,200,200)

    RIGHT_PANEL_W,MARGIN,bar_h,gap=340,20,30,12
    chart_x,chart_y= MARGIN,100; chart_w=WIN_W-RIGHT_PANEL_W-3*MARGIN
    chart_h=min(max(n*(bar_h+gap)+40,220),WIN_H-260)
    rows=[chart_y+chart_h-((i+1)*(bar_h+gap))+gap/2 for i in range(n)]
    max_time=df['Departure'].max()+2; scale_x=min(55,(chart_w-40)/(max_time+0.5))
    server_times,server_busy=build_server_busy_array(df)
    right_x=chart_x+chart_w+MARGIN; right_y=chart_y; right_w=RIGHT_PANEL_W-MARGIN; right_h=chart_h
    restart_button=pygame.Rect(right_x+20,right_y+right_h-60,right_w-40,42)
    current_t,sway,done=0.0,0.0,False

    while True:
        delta=clock.tick(60)/1000
        for e in pygame.event.get():
            if e.type==pygame.QUIT: pygame.quit(); sys.exit()
            if e.type==pygame.MOUSEBUTTONDOWN and e.button==1 and done and restart_button.collidepoint(e.pos): current_t,done=0,False

        screen.fill(WHITE)
        pygame.draw.rect(screen,LIGHT_GRAY,(chart_x,chart_y,chart_w,chart_h),border_radius=6)
        sy=chart_y-36
        for k,t in enumerate(server_times):
            x=chart_x+t*scale_x; color=GREEN if server_busy[k] else IDLE
            pygame.draw.rect(screen,color,(x,sy,max(1,0.2*scale_x),14))

        sway+=0.09
        for i in range(n):
            a,d,s,start,dep=df.at[i,'Arrival'],df.at[i,'Delay'],df.at[i,'Service'],df.at[i,'ServiceStart'],df.at[i,'Departure']
            ry=rows[i]; wait_fill=min(d,max(0,current_t-a)); serv_fill=min(s,max(0,current_t-start))
            if wait_fill>0: pygame.draw.rect(screen,ORANGE,(chart_x+a*scale_x,ry,wait_fill*scale_x,bar_h),border_radius=6)
            if serv_fill>0: pygame.draw.rect(screen,GREEN,(chart_x+(a+d)*scale_x,ry,serv_fill*scale_x,bar_h),border_radius=6)
            figx=chart_x+(a+d)*scale_x+serv_fill*scale_x if serv_fill>0 else chart_x+a*scale_x+wait_fill*scale_x
            draw_stick_figure(screen,figx,ry+bar_h/2+6,scale=1,sway=math.sin(sway+i))
            pygame.draw.rect(screen,GRID,(chart_x,ry+bar_h+2,chart_w,1))
            lab=F_BOLD.render(df.at[i,'Customer'],True,BLACK)
            screen.blit(lab,(chart_x-12-lab.get_width(),ry+(bar_h-lab.get_height())/2))

        pygame.draw.rect(screen,(245,245,247),(right_x,right_y,right_w,right_h),border_radius=6)
        screen.blit(F_TITLE.render("Summary (seconds)",True,BLACK),(right_x+12,right_y+8))
        for j,text in enumerate([f"Average delay: {avg_delay:.2f} s",
                                 f"Total idle time: {total_idle:.2f} s",
                                 f"Average # in queue: {q_n:.2f}",
                                 f"Server utilization: {u_n:.2f}"]):
            screen.blit(F_BOLD.render(text,True,BLACK),(right_x+12,right_y+44+j*30))

        if current_t>=max_time: pygame.draw.rect(screen,BLUE,restart_button,border_radius=6); screen.blit(F_BOLD.render("Restart",True,(255,255,255)),(restart_button.x+30,restart_button.y+8))
        pygame.display.flip()
        current_t+=delta if current_t<max_time else 0; done=done or current_t>=max_time

if __name__=="__main__": run()
