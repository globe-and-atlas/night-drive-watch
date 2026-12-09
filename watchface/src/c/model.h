#pragma once
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
int scene_phase(int hour, int mode);
bool scene_weather_fresh(int64_t now, int32_t at, int kind);
void scene_time(int hour,int minute,int mode,bool system24,char *out,size_t size);
