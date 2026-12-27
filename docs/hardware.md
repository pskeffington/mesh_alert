# Target hardware checks

On the operator host record `uname -r`, `lspci -nnk`, `ls -l /dev/dri /dev/kfd` and the relevant card's mem_info_vram_total in sysfs. Check runtime device access as the service user. Test FFmpeg ALSA or Pulse capture in dry-run and verify unplug recovery. Follow [runtime qualification](model-compatibility.md) and [soak testing](testing.md).

For an explicitly authorized paired test, isolate the private channel and verify region, channel index and stable USB path. First confirm dry-run on live authorized audio. Only then enable both radio flags. Compare sender timestamps and fixed advisory text against receiver logs for one sustained event. Verify no repeat, four clear clips and cooldown before a second event. Unplug and restore USB, verify restart, fresh health and absence of replay. Restore dry-run and record redacted evidence. Never use the public default channel or send test audio over radio.
