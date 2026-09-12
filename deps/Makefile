PREFIX=$(CURDIR)/build-root/usr/local
LIBDIR=$(PREFIX)/lib
BINDIR=$(PREFIX)/bin
INCLUDEDIR=$(PREFIX)/include
QUBESLIBDIR=$(CURDIR)/build-root/usr/lib/qubes

CC=clang

.PHONY: xen-libs
xen-libs:
	cd ./xen && ./configure \
		--disable-xen \
		--disable-docs \
		--disable-stubdom \
		--disable-tests \
		--disable-seabios \
		--disable-golang \
		--disable-pygrub \
		--disable-qemu-traditional \
		--disable-qemu-xen

	$(MAKE) -C ./xen/tools/include/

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
	CFLAGS='-I$(PREFIX)/include -DHAVE_XC_DOMAIN_GETINFO_SINGLE' \
		PREFIX=$(PREFIX) \
		$(MAKE) -C ./qubes-core-vchan-xen/ all LDFLAGS='-L$(LIBDIR)' CC=$(CC)

.PHONY: qubesdb
qubesdb:
	# cd ./qubes-core-qubesdb/ && git apply ./../patches/qubes-core-qubesdb_daemon_db-daemon.c || true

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

.PHONY: make-dirs
make-dirs:
	install -d -m 0755 $(LIBDIR) $(BINDIR) $(INCLUDEDIR) $(QUBESLIBDIR)

.PHONY: clean
clean:
	$(MAKE) -C ./qubes-core-qubesdb clean
	$(MAKE) -C ./qubes-core-vchan-xen clean
	$(MAKE) -C ./qubes-core-qrexec clean
	$(MAKE) -C ./xen clean || true
	rm -rf ./build-root/

all: make-dirs \
	install-xen-libs \
	install-qubes-vchan \
	install-qubesdb \
	install-qubes-core-qrexec
