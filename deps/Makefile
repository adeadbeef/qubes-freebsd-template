ROOTDIR=$(CURDIR)/build-root
PREFIX=$(ROOTDIR)/usr/local
LIBDIR=$(PREFIX)/lib
BINDIR=$(PREFIX)/bin
INCLUDEDIR=$(PREFIX)/include

QUBESLIBDIR=$(ROOTDIR)/usr/lib/qubes
QUBESRPCCMDDIR=$(ROOTDIR)/etc/qubes-rpc/

CC=gcc

.PHONY: xen-libs
xen-libs:
	cd ./xen && git apply ../patches/xen_tools_libs_vchan_init.c.patch || true

	cd ./xen && ./configure \
		--disable-xen \
		--disable-docs \
		--disable-stubdom \
		--disable-tests \
		--disable-seabios \
		--disable-golang \
		--disable-pygrub \
		--disable-qemu-traditional \
		--disable-qemu-xen \
		CC=$(CC) \

	$(MAKE) -C ./xen/tools/include/ CC=$(CC)

	$(MAKE) -C ./xen/tools/libs \
		SUBDIRS-y="toolcore toollog evtchn gnttab call foreignmemory devicemodel ctrl store vchan guest" \
		CC=$(CC)

	$(MAKE) -C ./xen/tools \
		SUBDIRS-y="xs-clients" CC=$(CC)

.PHONY: install-xen-libs
install-xen-libs: xen-libs
	cp -r $(CURDIR)/xen/tools/include/* $(INCLUDEDIR)
	for d in ./xen/tools/libs/*; do \
		if [ -d "$$d" ]; then \
			for l in $$(find "$$d" -name 'lib*.so*'); do \
				install -m 755 "$$l" $(LIBDIR); \
			done; \
		fi; \
	done

	install $(CURDIR)/xen/tools/xs-clients/xenstore-* $(BINDIR)

.PHONY: install-qubes-vchan
install-qubes-vchan: qubes-vchan
	install -d -m 0755 $(INCLUDEDIR)/vchan-xen/ $(LIBDIR)/pkgconfig/
	cd ./qubes-core-vchan-xen/vchan/ && \
		install -m 0644 libvchan.h $(INCLUDEDIR)/vchan-xen/ && \
		install -m 0644 vchan-xen.pc $(LIBDIR)/pkgconfig/ && \
		install -m 0755 libvchan-xen.so.1 $(LIBDIR)
	cd $(LIBDIR) && ln -sf libvchan-xen.so.1 libvchan-xen.so
	cd $(LIBDIR)/pkgconfig/ && ln -sf vchan-xen.pc vchan.pc

.PHONY: qubes-vchan
qubes-vchan:
	CFLAGS='-I$(INCLUDEDIR) -DHAVE_XC_DOMAIN_GETINFO_SINGLE' \
		PREFIX=$(PREFIX) \
		$(MAKE) -C ./qubes-core-vchan-xen/ all LDFLAGS='-L$(LIBDIR)' CC=$(CC)

.PHONY: qubesdb
qubesdb:
	cd ./qubes-core-qubesdb/ && git apply ../patches/qubes-core-qubesdb_client_qdb-client.c.patch || true

	CFLAGS='-I$(INCLUDEDIR) -Wno-unused-command-line-argument -include string.h -g -O0' \
		PKG_CONFIG_PATH='$(LIBDIR)/pkgconfig' \
		$(MAKE) -C ./qubes-core-qubesdb/daemon SYSTEMD=0 PREFIX=$(PREFIX) LDFLAGS='-L$(LIBDIR)' CC=$(CC)
	CFLAGS='-I$(INCLUDEDIR) -Wno-unused-command-line-argument -include string.h' \
		PKG_CONFIG_PATH='$(LIBDIR)/pkgconfig' \
		$(MAKE) -C ./qubes-core-qubesdb/client libqubesdb SYSTEMD=0 PREFIX=$(PREFIX) LDFLAGS='-L$(LIBDIR)' APPEND_LDFLAGS='-Wl,-soname,libqubesdb.so' CC=$(CC)
	CFLAGS='-I$(INCLUDEDIR) -Wno-unused-command-line-argument -include string.h' \
		PKG_CONFIG_PATH='$(LIBDIR)/pkgconfig' \
		$(MAKE) -C ./qubes-core-qubesdb/client qubesdb-cmd SYSTEMD=0 PREFIX=$(PREFIX) LDFLAGS='-L$(LIBDIR)' CC=$(CC)

.PHONY: install-qubesdb
install-qubesdb: qubesdb
	$(MAKE) -C ./qubes-core-qubesdb/daemon install \
		BINDIR=$(BINDIR) INCLUDEDIR=$(INCLUDEDIR) LIBDIR=$(LIBDIR)

	unlink $(BINDIR)/qubesdb-read || true
	unlink $(BINDIR)/qubesdb-write || true
	unlink $(BINDIR)/qubesdb-rm || true
	unlink $(BINDIR)/qubesdb-multiread || true
	unlink $(BINDIR)/qubesdb-list || true
	unlink $(BINDIR)/qubesdb-watch || true

	$(MAKE) -C ./qubes-core-qubesdb/client install \
		BINDIR=$(BINDIR) INCLUDEDIR=$(INCLUDEDIR) LIBDIR=$(LIBDIR)
	$(MAKE) -C ./qubes-core-qubesdb/include install \
		BINDIR=$(BINDIR) INCLUDEDIR=$(INCLUDEDIR) LIBDIR=$(LIBDIR)

.PHONY: qubes-core-qrexec
qubes-core-qrexec:
	cd ./qubes-core-qrexec/ && \
		for file in ../patches/qubes-core-qrexec_*; do \
			git apply "$$file" || true ; \
		done

	PKG_CONFIG_PATH='$(LIBDIR)/pkgconfig' \
		$(MAKE) -C ./qubes-core-qrexec/libqrexec all CC=$(CC) \
		CFLAGS='-I$(INCLUDEDIR)/vchan-xen/ -I. -I../libqrexec/ -Wno-int-conversion -Wall -Wextra -Werror -fPIC'

	PKG_CONFIG_PATH='$(LIBDIR)/pkgconfig' \
		$(MAKE) -C ./qubes-core-qrexec/agent qrexec-agent qrexec-fork-server qrexec-client-vm CC=$(CC) \
		CFLAGS='-I$(INCLUDEDIR)/vchan-xen/ -I. -I../libqrexec/ -Wall -Wextra -Werror -fPIC'

.PHONY: install-qubes-core-qrexec
install-qubes-core-qrexec: qubes-core-qrexec
	install ./qubes-core-qrexec/agent/qrexec-agent \
		./qubes-core-qrexec/agent/qrexec-client-vm \
		./qubes-core-qrexec/agent/qrexec-fork-server \
		$(BINDIR)
	install ./qubes-core-qrexec/agent/qrexec-client-vm \
		./qubes-core-qrexec/lib/qubes-rpc-multiplexer \
		$(QUBESLIBDIR)
	install ./qubes-core-qrexec/libqrexec/libqrexec-utils.so \
		./qubes-core-qrexec/libqrexec/libqrexec-utils.so.4 \
		$(LIBDIR)

.PHONY: qubes-linux-utils
qubes-linux-utils:
	cd ./qubes-linux-utils/ && \
		for file in ../patches/qubes-linux-utils_*; do \
			git apply "$$file" || true ; \
		done

	$(MAKE) -C ./qubes-linux-utils/qrexec-lib/ unicode-generator
	cd ./qubes-linux-utils/qrexec-lib/ \
		&& LDFLAGS='-L$(LIBDIR)' PKG_CONFIG_PATH='$(LIBDIR)/pkgconfig' $(MAKE) \
			CC=$(CC) LIBDIR=$(LIBDIR) INCLUDEDIR=$(INCLUDEDIR) \
			CFLAGS='-I. -Wall -Wextra -Werror -fPIC'
	$(MAKE) -C ./qubes-linux-utils/qrexec-lib/ install LIBDIR=$(LIBDIR) INCLUDEDIR=$(INCLUDEDIR)

	CFLAGS='-DUSE_XENSTORE_H -I$(INCLUDEDIR)' \
	       $(MAKE) -C ./qubes-linux-utils/qmemman/ meminfo-writer CC=$(CC) LDFLAGS='-L$(LIBDIR)'
	install -m 755 ./qubes-linux-utils/qmemman/meminfo-writer $(BINDIR)

.PHONY: qubes-core-agent-linux
qubes-core-agent-linux: qubes-linux-utils
	cd ./qubes-core-agent-linux/ && \
		for file in ../patches/qubes-core-agent-linux_*; do \
			git apply "$$file" || true ; \
		done

	CFLAGS='-I$(INCLUDEDIR) -Wall -Wextra -Werror -Wno-unused-command-line-argument -Wno-unused-but-set-variable -fPIC' \
		$(MAKE) -C ./qubes-core-agent-linux/qubes-rpc/ \
			CC=$(CC) LDFLAGS='-L$(LIBDIR) -lutil'

	# install -d -m 0755 $(QUBESLIBDIR)/init/
	# mkdir -p $(QUBESRPCCMDDIR)
	# mkdir -p $(PREFIX)/etc/qubes/suspend-pre.d
	# mkdir -p $(PREFIX)/etc/qubes/suspend-post.d
	# mkdir -p $(PREFIX)/etc/qubes/post-install.d

	# ln -s qvm-open-in-vm $(DESTDIR)$(BINDIR)/qvm-open-in-dvm
	cd ./qubes-core-agent-linux/qubes-rpc/ && \
		install \
			qubes-open \
			qvm-open-in-vm \
			qvm-run-vm \
			qvm-sync-clock \
			qvm-copy \
			$(BINDIR)

	install -m 755 ./qubes-core-agent-linux/app-menu/qubes-session-autostart $(BINDIR)
	install -m 755 ./qubes-core-agent-linux/vm-systemd/qubes-random-seed.sh $(QUBESLIBDIR)

	cd $(BINDIR) && \
		ln -sf qvm-copy qvm-move-to-vm && \
		ln -sf qvm-copy qvm-move && \
		ln -sf qvm-copy qvm-copy-to-vm

	cd ./qubes-core-agent-linux/qubes-rpc/ && \
		install \
			prepare-suspend \
			resize-rootfs \
			qfile-agent \
			qopen-in-vm \
			qrun-in-vm \
			qubes-sync-clock \
			tar2qfile \
			vm-file-editor \
			xdg-icon \
			qvm-template-repo-query \
			qubes-fs-tree-check \
			qvm-copy-to-vm.gnome \
			$(QUBESLIBDIR)

	cd $(QUBESLIBDIR) && \
		ln -sf qvm-copy-to-vm.gnome qvm-move-to-vm.gnome && \
		ln -sf qvm-copy-to-vm.gnome qvm-copy-to-vm.kde && \
		ln -sf qvm-copy-to-vm.gnome qvm-move-to-vm.kde

	# Install qfile-unpacker as SUID, because it will fail to receive
	# files from other vm.
	install -m 4755 ./qubes-core-agent-linux/qubes-rpc/qfile-unpacker $(QUBESLIBDIR)
	# This version isn't confined by SELinux, so it supports other
	# home directories.
	install -m 4755 ./qubes-core-agent-linux/qubes-rpc/qfile-unpacker $(BINDIR)
	cd ./qubes-core-agent-linux/qubes-rpc/ && \
		install \
			qubes.Filecopy qubes.OpenInVM qubes.VMShell \
			qubes.VMRootShell \
			qubes.VMExec \
			qubes.OpenURL \
			qubes.SuspendPre qubes.SuspendPost qubes.GetAppmenus \
			qubes.SuspendPreAll \
			qubes.SuspendPostAll \
			qubes.WaitForSession \
			qubes.DetachPciDevice \
			qubes.Backup qubes.Restore \
			qubes.RegisterBackupLocation \
			qubes.RestoreById \
			qubes.SelectFile qubes.SelectDirectory \
			qubes.GetImageRGBA \
			qubes.SetDateTime \
			qubes.InstallUpdatesGUI \
			qubes.ResizeDisk \
			qubes.StartApp \
			qubes.PostInstall \
			qubes.GetDate \
			qubes.ShowInTerminal \
			qubes.TemplateSearch \
			qubes.TemplateDownload \
			$(QUBESRPCCMDDIR)

	cd $(QUBESRPCCMDDIR) && \
		ln -sf qubes.VMExec qubes.VMExecGUI && \
		ln -sf /dev/tcp/127.0.0.1 qubes.ConnectTCP && \
		ln -sf /dev/tcp/127.0.0.1/8082 qubes.UpdatesProxy

	install ./qubes-core-agent-linux/network/qvm-connect-tcp $(BINDIR)
	cp -af ./qubes-core-agent-linux/init $(QUBESLIBDIR)

	install -m 755 \
		./qubes-core-agent-linux/vm-systemd/qubes-early-vm-config.sh \
		./qubes-core-agent-linux/vm-systemd/mount-dirs.sh \
		./qubes-core-agent-linux/vm-systemd/bind-dirs.sh \
		$(QUBESLIBDIR)/init/

	# set symlinks at runtime
	# rm $(QUBESRPCCMDDIR)/qubes.UpdatesProxy
	# rm $(QUBESRPCCMDDIR)/qubes.ConnectTCP

.PHONY: qubes-gui
qubes-gui:
	cd ./qubes-gui-agent-linux/ && \
		for file in ../patches/qubes-gui-agent-linux_*; do \
			git apply "$$file" || true ; \
		done

	PKG_CONFIG_PATH='$(LIBDIR)/pkgconfig' \
		$(MAKE) -C ./qubes-gui-agent-linux \
			gui-agent/qubes-gui \
			gui-agent/qubes-gui-runuser \
			xf86-input-mfndev/src/.libs/qubes_drv.so \
			xf86-video-dummy/src/.libs/dummyqbs_drv.so \
			xf86-qubes-common/libxf86-qubes-common.so \
		CC=$(CC) \
		CFLAGS='-I. -I$(INCLUDEDIR)/vchan-xen/ -I../include -I$(INCLUDEDIR) -I/usr/local/include -I$(CURDIR)/qubes-gui-common/include -Wall -Wextra -Werror -Wno-unused-parameter -Wno-missing-field-initializers -Wno-sign-compare -Wno-unused-variable -Wno-unused-but-set-variable -fPIC' \
		LDFLAGS="-L$(LIBDIR) -L/usr/local/lib" \

install-gui: qubes-gui
	cd qubes-gui-agent-linux && \
		install gui-agent/qubes-gui $(ROOTDIR)/usr/bin/qubes-gui && \
		install gui-agent/qubes-gui-runuser $(ROOTDIR)/usr/bin/qubes-gui-runuser && \
		install -d $(ROOTDIR)/etc/qubes/post-install.d && \
		install -m 0755 appvm-scripts/etc/qubes/post-install.d/20-qubes-guivm-gui-agent.sh \
			$(ROOTDIR)/etc/qubes/post-install.d/20-qubes-guivm-gui-agent.sh && \
		install appvm-scripts/usrbin/qubes-session \
			$(ROOTDIR)/usr/bin/qubes-session && \
		install appvm-scripts/usrbin/qubes-run-xorg \
			$(ROOTDIR)/usr/bin/qubes-run-xorg && \
		install appvm-scripts/usrbin/qubes-run-xephyr \
			$(ROOTDIR)/usr/bin/qubes-run-xephyr && \
		install appvm-scripts/usrbin/qubes-start-xephyr \
			$(ROOTDIR)/usr/bin/qubes-start-xephyr && \
		install appvm-scripts/usrbin/qubes-run-x11vnc \
			$(ROOTDIR)/usr/bin/qubes-run-x11vnc && \
		install appvm-scripts/usrbin/qubes-change-keyboard-layout \
			$(ROOTDIR)/usr/bin/qubes-change-keyboard-layout && \
		install appvm-scripts/usrbin/qubes-set-monitor-layout \
			$(ROOTDIR)/usr/bin/qubes-set-monitor-layout && \
		install xf86-qubes-common/libxf86-qubes-common.so \
			$(LIBDIR)/libxf86-qubes-common.so && \
		install xf86-input-mfndev/src/.libs/qubes_drv.so \
			$(LIBDIR)/xorg/modules/drivers/qubes_drv.so && \
		install xf86-video-dummy/src/.libs/dummyqbs_drv.so \
			$(LIBDIR)/xorg/modules/drivers/dummyqbs_drv.so && \
		install -m 0644 appvm-scripts/etc/X11/xorg-qubes.conf.template \
			$(ROOTDIR)/etc/X11/xorg-qubes.conf.template && \
		install -m 0644 appvm-scripts/etc/X11/xorg-qubes-x11vnc.conf.template \
			$(ROOTDIR)/etc/X11/xorg-qubes-x11vnc.conf.template && \
		install -m 0644 appvm-scripts/etc/profile.d/qubes-gui.sh \
			$(ROOTDIR)/etc/profile.d/qubes-gui.sh && \
		install -m 0644 appvm-scripts/etc/profile.d/qubes-gui.csh \
			$(ROOTDIR)/etc/profile.d/qubes-gui.csh && \
		ln -sf ../../usr/bin/qubes-set-monitor-layout \
			$(ROOTDIR)/etc/qubes-rpc/qubes.SetMonitorLayout && \
		ln -sf ../../usr/bin/qubes-start-xephyr \
			$(ROOTDIR)/etc/qubes-rpc/qubes.GuiVMSession && \
		install window-icon-updater/icon-sender \
			$(ROOTDIR)/usr/lib/qubes/icon-sender && \
		install -m 0644 appvm-scripts/etc/xdgautostart/qubes-keymap.desktop \
			$(PREFIX)/etc/xdg/autostart/qubes-keymap.desktop && \
		install -m 0644 appvm-scripts/etc/xdgautostart/qubes-qrexec-fork-server.desktop \
			$(PREFIX)/etc/xdg/autostart/qubes-qrexec-fork-server.desktop && \
		install -m 0644 window-icon-updater/qubes-icon-sender.desktop \
			$(PREFIX)/etc/xdg/autostart/qubes-icon-sender.desktop && \
		install -m 0644 appvm-scripts/etc/xdgautostart/qubes-gtk4-workarounds.desktop \
			$(PREFIX)/etc/xdg/autostart/qubes-gtk4-workarounds.desktop && \
		install appvm-scripts/usr/lib/qubes/qubes-gui-agent-pre.sh \
			$(ROOTDIR)/usr/lib/qubes/qubes-gui-agent-pre.sh && \
		install appvm-scripts/usr/lib/qubes/qubes-keymap.sh \
			$(ROOTDIR)/usr/lib/qubes/qubes-keymap.sh && \
		install appvm-scripts/usr/lib/qubes/qubes-xorg-wrapper \
			$(ROOTDIR)/usr/lib/qubes/qubes-xorg-wrapper && \
		install appvm-scripts/usr/lib/qubes/gtk4-workarounds.sh \
			$(ROOTDIR)/usr/lib/qubes/gtk4-workarounds.sh

.PHONY: install-pkg-managers
install-pkg-managers:
	cd ./qubes-core-agent-linux/package-managers/ && \
		install \
			upgrades-installed-check \
			upgrades-status-notify \
			$(QUBESLIBDIR)

.PHONY: make-dirs
make-dirs:
	install -d -m 0755 \
		$(LIBDIR) $(BINDIR) $(INCLUDEDIR) $(QUBESLIBDIR) $(QUBESRPCCMDDIR) \
		$(ROOTDIR)/usr/bin $(PREFIX)/etc/xdg/autostart $(ROOTDIR)/etc/X11 \
		$(ROOTDIR)/etc/profile.d $(LIBDIR)/xorg/modules/drivers

.PHONY: clean
clean:
	$(MAKE) -C ./qubes-core-qubesdb clean
	$(MAKE) -C ./qubes-core-vchan-xen clean
	$(MAKE) -C ./qubes-core-qrexec clean
	$(MAKE) -C ./qubes-gui-agent-linux clean
	$(MAKE) -C ./xen clean || true
	rm -rf ./build-root/

all: make-dirs \
	install-xen-libs \
	install-qubes-vchan \
	install-qubesdb \
	install-qubes-core-qrexec \
	qubes-core-agent-linux \
	install-gui
