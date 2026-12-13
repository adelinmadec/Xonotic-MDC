#ifndef XONOTIC_PSP_PLATFORM_H
#define XONOTIC_PSP_PLATFORM_H
#include <stdint.h>
#include <stddef.h>
/* Initial DarkPlaces-to-PSP platform boundary. */
uint32_t XonoticPSP_Milliseconds(void);
int XonoticPSP_ReadPad(uint32_t *buttons, int *analog_x, int *analog_y);
int XonoticPSP_FileOpen(const char *path, int flags, int mode);
int XonoticPSP_FileRead(int handle, void *buffer, size_t bytes);
int XonoticPSP_FileWrite(int handle, const void *buffer, size_t bytes);
int XonoticPSP_FileClose(int handle);
int XonoticPSP_FileSeek(int handle, int offset, int origin);
unsigned int XonoticPSP_FreeMemory(void);
#endif
