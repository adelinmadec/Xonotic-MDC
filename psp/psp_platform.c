#include "psp_platform.h"
#include <pspkernel.h>
#include <pspctrl.h>
#include <pspiofilemgr.h>
uint32_t XonoticPSP_Milliseconds(void) { return (uint32_t)(sceKernelGetSystemTimeLow() / 1000U); }
int XonoticPSP_ReadPad(uint32_t *buttons, int *analog_x, int *analog_y) {
    SceCtrlData pad;
    if (!buttons || !analog_x || !analog_y) return -1;
    sceCtrlReadBufferPositive(&pad, 1);
    *buttons = (uint32_t)pad.Buttons;
    *analog_x = (int)pad.Lx - 128;
    *analog_y = (int)pad.Ly - 128;
    return 0;
}
int XonoticPSP_FileOpen(const char *path, int flags, int mode) {
    if (!path) return -1;
    return (int)sceIoOpen(path, flags, (SceMode)mode);
}
int XonoticPSP_FileRead(int handle, void *buffer, size_t bytes) {
    if (handle < 0 || (!buffer && bytes)) return -1;
    return (int)sceIoRead((SceUID)handle, buffer, (SceSize)bytes);
}
int XonoticPSP_FileWrite(int handle, const void *buffer, size_t bytes) {
    if (handle < 0 || (!buffer && bytes)) return -1;
    return (int)sceIoWrite((SceUID)handle, buffer, (SceSize)bytes);
}
int XonoticPSP_FileClose(int handle) { return handle < 0 ? -1 : (int)sceIoClose((SceUID)handle); }
int XonoticPSP_FileSeek(int handle, int offset, int origin) {
    return handle < 0 ? -1 : (int)sceIoLseek((SceUID)handle, (SceOff)offset, origin);
}
unsigned int XonoticPSP_FreeMemory(void) { return (unsigned int)sceKernelTotalFreeMemSize(); }
