#include <pspkernel.h>
#include <pspdebug.h>
#include <pspctrl.h>
#include <pspdisplay.h>
#include "psp_platform.h"
PSP_MODULE_INFO("Xonotic PSP Port Test", 0, 0, 1);
PSP_MAIN_THREAD_ATTR(THREAD_ATTR_USER | THREAD_ATTR_VFPU);
int main(void) {
    uint32_t buttons = 0;
    int analog_x = 0, analog_y = 0;
    pspDebugScreenInit();
    sceCtrlSetSamplingCycle(0);
    sceCtrlSetSamplingMode(PSP_CTRL_MODE_ANALOG);
    pspDebugScreenSetXY(0, 0);
    pspDebugScreenPrintf("XONOTIC PSP PLATFORM LAYER\n");
    pspDebugScreenPrintf("--------------------------\n");
    pspDebugScreenPrintf("Timer, controller and file I/O wrappers\n");
    pspDebugScreenPrintf("Free memory: %u bytes\n", XonoticPSP_FreeMemory());
    pspDebugScreenPrintf("Platform-layer test only; NOT the full game.\n");
    pspDebugScreenPrintf("Press CROSS to exit.\n");
    for (;;) {
        XonoticPSP_ReadPad(&buttons, &analog_x, &analog_y);
        pspDebugScreenSetXY(0, 8);
        pspDebugScreenPrintf("Time: %u ms       \n", XonoticPSP_Milliseconds());
        pspDebugScreenPrintf("Analog: X=%4d Y=%4d  \n", analog_x, analog_y);
        if (buttons & PSP_CTRL_CROSS) break;
        sceDisplayWaitVblankStart();
    }
    sceKernelExitGame();
    return 0;
}
