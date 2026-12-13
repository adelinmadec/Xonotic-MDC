#include <pspkernel.h>
#include <pspdebug.h>
#include <pspctrl.h>
#include <pspdisplay.h>

PSP_MODULE_INFO("Xonotic PSP Port Test", 0, 0, 1);
PSP_MAIN_THREAD_ATTR(THREAD_ATTR_USER | THREAD_ATTR_VFPU);

int main(void)
{
    SceCtrlData pad;
    pspDebugScreenInit();
    sceCtrlSetSamplingCycle(0);
    sceCtrlSetSamplingMode(PSP_CTRL_MODE_ANALOG);

    pspDebugScreenSetXY(0, 0);
    pspDebugScreenPrintf("XONOTIC PSP PORT WORKSPACE\n");
    pspDebugScreenPrintf("--------------------------\n");
    pspDebugScreenPrintf("PSPSDK toolchain smoke test\n");
    pspDebugScreenPrintf("This is NOT the Xonotic game yet.\n\n");
    pspDebugScreenPrintf("Press CROSS to exit.\n");

    for (;;) {
        sceCtrlReadBufferPositive(&pad, 1);
        if (pad.Buttons & PSP_CTRL_CROSS)
            break;
        sceDisplayWaitVblankStart();
    }

    sceKernelExitGame();
    return 0;
}
