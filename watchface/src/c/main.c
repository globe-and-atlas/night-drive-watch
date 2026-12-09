#include <pebble.h>
#include "config.h"
#include "model.h"
static Window *window;
static Layer *face;
static GBitmap *background;
static int width,height;
static struct tm current;
static int time_format,date_format,palette,scene_mode;
static int weather_enabled=1;
static int32_t weather_at;
static int current_kind=-1;
static time_t next_request;
static AppTimer *animation;
static int frame;
#if FIXTURE
static int fixture_hour=22,fixture_minute=8;
static int32_t fixture_now;
static bool proof;
#endif
static const uint32_t inks[]={0xAAFFAA,0xFFAA00,0x55FFFF,0xFFAAFF};
static const uint8_t numerals[10][7]={
 {14,17,19,21,25,17,14},{4,12,4,4,4,4,14},
 {14,17,1,2,4,8,31},{30,1,1,14,1,1,30},
 {2,6,10,18,31,2,2},{31,16,16,30,1,1,30},
 {14,16,16,30,17,17,14},{31,1,2,4,8,8,8},
 {14,17,17,14,17,17,14},{14,17,17,15,1,1,14}};
static void box(GContext *ctx,int x,int y,int w,int h,uint32_t color) {
 graphics_context_set_fill_color(ctx,GColorFromHEX(color));
 graphics_fill_rect(ctx,GRect(x,y,w,h),0,GCornerNone);
}
static void stroke(GContext *ctx,int x,int y,int ex,int ey,uint32_t color) {
 graphics_context_set_stroke_width(ctx,1);
 graphics_context_set_stroke_color(ctx,GColorFromHEX(color));
 graphics_draw_line(ctx,GPoint(x,y),GPoint(ex,ey));
}
static void text(GContext *ctx,const char *value,GRect rect,uint32_t ink) {
 graphics_context_set_text_color(ctx,GColorFromHEX(ink));
 graphics_draw_text(ctx,value,fonts_get_system_font(FONT_KEY_GOTHIC_14),rect,
                    GTextOverflowModeTrailingEllipsis,GTextAlignmentCenter,NULL);
}
static void digits(GContext *ctx,const char *value,GRect area,uint32_t ink) {
 const int columns=25;
 int offset=0;
 for(int i=0;value[i];i++) {
  const int count=value[i]==':'?1:5;
  for(int y=0;y<7;y++) for(int x=0;x<count;x++) {
   bool on=value[i]==':'?(y==2||y==4):((numerals[value[i]-'0'][y]>>(4-x))&1);
   if(on) {
    int left=area.origin.x+(offset+x)*area.size.w/columns;
    int right=area.origin.x+(offset+x+1)*area.size.w/columns;
    int top=area.origin.y+y*area.size.h/7;
    int bottom=area.origin.y+(y+1)*area.size.h/7;
    box(ctx,left,top,right-left,bottom-top,ink);
   }
  }
  offset+=count+1;
 }
}
static int64_t now_seconds(void) {
#if FIXTURE
 if(fixture_now>0) return fixture_now;
#endif
 return time(NULL);
}
static bool use24(void) {
 return time_format==2 || (!time_format && clock_is_24h_style());
}
static bool fresh(void) {
 return weather_enabled && scene_weather_fresh(now_seconds(),weather_at,current_kind);
}
#if FACE_STYLE == 0
static void draw_window(GContext *ctx) {
 const int x=width*2/100,y=height*4/100,w=width*37/100,h=height*36/100;
 int phase=scene_phase(current.tm_hour,scene_mode);
 bool wet=scene_mode==4 || (fresh() && current_kind>=3);
 const uint32_t skies[]={0x55AAFF,0xAA5555,0x000055};
 box(ctx,x,y,w,h,skies[phase]);
 if(phase==0) {
  box(ctx,x+w-14,y+7,7,7,0xFFFF55);
  box(ctx,x+5,y+13,15,3,0xAAFFFF);
 } else if(phase==1) {
  box(ctx,x,y+h/3,w,h/4,0xFFAA55);
 } else {
  box(ctx,x+w-14,y+7,5,6,0xFFFFAA);
  for(int i=0;i<6;i++) box(ctx,x+4+(i*17)%(w-8),y+4+(i*11)%(h/2),1,1,0xAAAAFF);
 }
 for(int i=0;i<5;i++) {
  int bw=w/5+1,bh=h/4+(i*13)%(h/3);
  int bx=x+i*w/5,by=y+h-bh;
  box(ctx,bx,by,bw,bh,phase==0?0x0055AA:0x000055);
  if(phase>0) for(int row=0;row<3;row++) box(ctx,bx+3,by+4+row*7,2,3,0xFFAA55);
 }
 if(wet) for(int i=0;i<18;i++) {
  int rx=x+3+(i*19)%(w-6),ry=y+2+(i*29)%(h-10);
  if(fresh() && current_kind==4) box(ctx,rx,ry,2,2,0xFFFFFF);
  else stroke(ctx,rx,ry,rx-2,ry+5,0x55AAFF);
 }
 stroke(ctx,x+w/2,y,x+w/2,y+h,0x000055);
 stroke(ctx,x,y+h/2,x+w,y+h/2,0x000055);
}
#endif
static void draw(Layer *layer,GContext *ctx) {
 (void)layer;
 graphics_context_set_antialiased(ctx,false);
 graphics_context_set_compositing_mode(ctx,GCompOpSet);
 graphics_draw_bitmap_in_rect(ctx,background,GRect(0,0,width,height));
 uint32_t ink=inks[palette];
 GRect clock_area,metadata;
#if FACE_STYLE == 0
 draw_window(ctx);
 clock_area=GRect(width*28/100,height*46/100,width*39/100,height*12/100);
 metadata=GRect(width*27/100,height*60/100,width*41/100,15);
#elif FACE_STYLE == 1
 ink=inks[palette==0?1:palette==1?0:palette];
 clock_area=GRect(width*29/100,height*80/100,width*43/100,height*11/100);
 if(width==144) clock_area.origin.y-=3;
 if(width==height) clock_area=GRect(width*28/100,height*76/100,width*44/100,height*11/100);
 metadata=GRect(clock_area.origin.x,clock_area.origin.y+clock_area.size.h+2,clock_area.size.w,16);
#else
 ink=palette==0?0xFFFFAA:inks[palette];
 clock_area=GRect(width*26/100,height*31/100,width*48/100,height*14/100);
 metadata=GRect(width*25/100,height*46/100,width/2,16);
 text(ctx,"ARCADE",GRect(width*30/100,height*8/100,width*40/100,20),0x000000);
 // Original ships and targets are positioned by the current minute.
 const int ship=width*47/100+(frame%3-1)*2;
 box(ctx,ship,height*58/100,9,3,ink);
 box(ctx,ship+3,height*58/100-3,3,3,ink);
 for(int i=0;i<3;i++) {
  int x=width*30/100+i*width*16/100;
  int y=height*53/100+(current.tm_min+i)%2*2;
  box(ctx,x,y,7,4,i==1?0xFF55AA:0xAAFF55);
  box(ctx,x+1,y-2,2,2,ink);
  box(ctx,x+5,y-2,2,2,ink);
 }
#endif
 box(ctx,clock_area.origin.x-2,clock_area.origin.y-2,clock_area.size.w+4,clock_area.size.h+4,0x000000);
 char value[16];
 scene_time(current.tm_hour,current.tm_min,time_format,clock_is_24h_style(),value,sizeof(value));
 digits(ctx,value,clock_area,ink);
 char detail[24]="";
 if(date_format==1) snprintf(detail,sizeof(detail),"%04d-%02d-%02d",current.tm_year+1900,current.tm_mon+1,current.tm_mday);
 if(date_format==2) snprintf(detail,sizeof(detail),"%02d/%02d/%04d",current.tm_mon+1,current.tm_mday,current.tm_year+1900);
 if(date_format==3) snprintf(detail,sizeof(detail),"%02d/%02d/%04d",current.tm_mday,current.tm_mon+1,current.tm_year+1900);
 if(!date_format && !use24()) snprintf(detail,sizeof(detail),"%s",current.tm_hour>=12?"PM":"AM");
 box(ctx,metadata.origin.x,metadata.origin.y,metadata.size.w,metadata.size.h,0x000000);
 text(ctx,detail,metadata,ink);
 if(date_format && !use24()) text(ctx,current.tm_hour>=12?"PM":"AM",
  GRect(clock_area.origin.x,clock_area.origin.y-16,clock_area.size.w,15),ink);
#if FACE_STYLE == 0
 if(!date_format && use24()) text(ctx,fresh()?(current_kind>=3?"RAIN":"CLEAR"):"OFFLINE",metadata,ink);
#endif
#if FIXTURE
 if(proof) {
  box(ctx,width/2-4,20,2,2,0xFF00FF);
  box(ctx,width/2+2,20,2,2,0x00FF00);
 }
#endif
}
#if FACE_STYLE == 2
static void advance(void *context) {
 (void)context;
 animation=NULL;
 frame++;
 layer_mark_dirty(face);
 if(frame<4) animation=app_timer_register(180,advance,NULL);
}
#endif
static void request_weather(void) {
#if FACE_STYLE == 0
 if(!weather_enabled || !connection_service_peek_pebble_app_connection() || time(NULL)<next_request) return;
 DictionaryIterator *iter;
 if(app_message_outbox_begin(&iter)==APP_MSG_OK) {
  dict_write_uint8(iter,MESSAGE_KEY_WeatherRequest,1);
  if(app_message_outbox_send()==APP_MSG_OK) next_request=time(NULL)+1800;
 }
#endif
}
static void tick(struct tm *now,TimeUnits units) {
 current=*now;
#if FIXTURE
 current.tm_hour=fixture_hour;
 current.tm_min=fixture_minute;
 current.tm_year=126; current.tm_mon=10; current.tm_mday=19;
#endif
 if(units&MINUTE_UNIT) request_weather();
#if FACE_STYLE == 2
 if(units&MINUTE_UNIT) {
  if(animation) app_timer_cancel(animation);
  frame=0;
  animation=app_timer_register(180,advance,NULL);
 }
#endif
 layer_mark_dirty(face);
}
static bool number(DictionaryIterator *it,uint32_t key,int *value) {
 Tuple *tuple=dict_find(it,key);
 if(!tuple || (tuple->type!=TUPLE_INT && tuple->type!=TUPLE_UINT)) return false;
 if(tuple->length==1) *value=tuple->type==TUPLE_INT?tuple->value->int8:tuple->value->uint8;
 else if(tuple->length==2) *value=tuple->type==TUPLE_INT?tuple->value->int16:tuple->value->uint16;
 else if(tuple->length==4) *value=tuple->value->int32;
 else return false;
 return true;
}
static void setting(DictionaryIterator *it,int key,int max,int *value) {
 int incoming;
 if(number(it,key,&incoming) && incoming>=0 && incoming<=max) {
  *value=incoming;
  persist_write_int(key,incoming);
 }
}
static void inbox(DictionaryIterator *it,void *context) {
 (void)context;
 setting(it,MESSAGE_KEY_TimeFormat,2,&time_format);
 setting(it,MESSAGE_KEY_DateFormat,3,&date_format);
 setting(it,MESSAGE_KEY_Palette,3,&palette);
 setting(it,MESSAGE_KEY_SceneMode,4,&scene_mode);
 setting(it,MESSAGE_KEY_WeatherEnabled,1,&weather_enabled);
#if FIXTURE
 int v;
 if(number(it,11000,&v) && v>=0 && v<24) fixture_hour=v;
 if(number(it,11001,&v) && v>=0 && v<60) fixture_minute=v;
 if(number(it,11002,&v) && v>0) fixture_now=v;
 if(number(it,11022,&v)) proof=v==1;
#endif
 int incoming_at,incoming_kind;
 if(number(it,MESSAGE_KEY_WeatherAt,&incoming_at) && number(it,MESSAGE_KEY_CurrentKind,&incoming_kind) &&
    incoming_at>=weather_at && scene_weather_fresh(now_seconds(),incoming_at,incoming_kind)) {
  weather_at=incoming_at;current_kind=incoming_kind;
  persist_write_int(MESSAGE_KEY_WeatherAt,weather_at);
  persist_write_int(MESSAGE_KEY_CurrentKind,current_kind);
 }
 if(!weather_enabled) {weather_at=0;current_kind=-1;}
 time_t now=time(NULL);
 tick(localtime(&now),0);
}
static void restore(int key,int max,int *value) {
 if(persist_exists(key)) {
  int saved=persist_read_int(key);
  if(saved>=0 && saved<=max) *value=saved;
 }
}
static void init(void) {
 restore(MESSAGE_KEY_TimeFormat,2,&time_format);restore(MESSAGE_KEY_DateFormat,3,&date_format);
 restore(MESSAGE_KEY_Palette,3,&palette);restore(MESSAGE_KEY_SceneMode,4,&scene_mode);
 restore(MESSAGE_KEY_WeatherEnabled,1,&weather_enabled);
 weather_at=persist_read_int(MESSAGE_KEY_WeatherAt);
 if(persist_exists(MESSAGE_KEY_CurrentKind)) current_kind=persist_read_int(MESSAGE_KEY_CurrentKind);
 window=window_create();
 Layer *root=window_get_root_layer(window);
 GRect bounds=layer_get_bounds(root);width=bounds.size.w;height=bounds.size.h;
 background=gbitmap_create_with_resource(RESOURCE_ID_SCENE);
 face=layer_create(bounds);layer_set_update_proc(face,draw);layer_add_child(root,face);
 window_stack_push(window,true);
 app_message_register_inbox_received(inbox);app_message_open(512,64);
 time_t now=time(NULL);tick(localtime(&now),0);
 tick_timer_service_subscribe(MINUTE_UNIT,tick);
 next_request=time(NULL)+30;
}
static void deinit(void) {
 if(animation) app_timer_cancel(animation);
 tick_timer_service_unsubscribe();app_message_deregister_callbacks();
 layer_destroy(face);gbitmap_destroy(background);window_destroy(window);
}
int main(void) {init();app_event_loop();deinit();}
