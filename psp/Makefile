TARGET = build/xonotic-psp-port-test
OBJS = main.o

INCDIR =
CFLAGS = -O2 -G0 -Wall
CXXFLAGS = $(CFLAGS) -fno-exceptions -fno-rtti
ASFLAGS = $(CFLAGS)

LIBS =

EXTRA_TARGETS = EBOOT.PBP
PSP_EBOOT_TITLE = Xonotic PSP Port Test

BUILD_DIR = build
include $(PSPSDK)/lib/build.mak

.PHONY: all clean
all: $(BUILD_DIR)/EBOOT.PBP

EBOOT.PBP: $(TARGET).elf
	mkdir -p $(BUILD_DIR)
	$(STRIP) $(TARGET).elf -o $(BUILD_DIR)/EBOOT.ELF
	$(MKSFO) "$(PSP_EBOOT_TITLE)" $(BUILD_DIR)/PARAM.SFO
	$(PACK_PBP) $(BUILD_DIR)/EBOOT.PBP $(BUILD_DIR)/PARAM.SFO NULL NULL NULL NULL NULL $(BUILD_DIR)/EBOOT.ELF NULL

clean:
	$(MAKE) -f $(PSPSDK)/lib/build.mak clean
	rm -rf $(BUILD_DIR)
