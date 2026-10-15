PORTNAME=	xen-libs
DISTVERSION=	4.19.3
CATEGORIES=	emulators
MASTER_SITES=	https://downloads.xenproject.org/release/xen/$(DISTVERSION)/
DISTNAME=	xen-${DISTVERSION}

MAINTAINER=	_deadbeef@tuta.com
COMMENT=	Libraries for Xen tools
WWW=		https://github.com/adeadbeef/qubes-freebsd-template

USES=		gmake
HAS_CONFIGURE=	yes
CONFIGURE_ARGS= --disable-xen \
		--disable-docs \
		--disable-stubdom \
		--disable-tests \
		--disable-seabios \
		--disable-golang \
		--disable-pygrub \
		--disable-qemu-traditional \
		--disable-qemu-xen

CONFIGURE_ENV+=	CFLAGS="${CFLAGS} -I${LOCALBASE}/include" LDFLAGS="${LDFLAGS} -L${LOCALBASE}/lib"

do-build:
	${MAKE_CMD} -C ${WRKSRC}/tools/include

	${MAKE_CMD} -C ${WRKSRC}/tools/libs \
		SUBDIRS-y="toolcore toollog evtchn gnttab call foreignmemory devicemodel ctrl store vchan guest" \
		CC=${CC}

	${MAKE_CMD} -C ${WRKSRC}/tools \
		SUBDIRS-y="xs-clients" CC=${CC}

do-install:
	${INSTALL_DATA} ${WRKSRC}/tools/include/*.h ${STAGEDIR}${PREFIX}/include
	for d in ${WRKSRC}/tools/libs/*; do \
		if [ -d "$$d" ]; then \
			for l in $$(find "$$d" -name 'lib*.so*'); do \
				${INSTALL_LIB} "$$l" ${STAGEDIR}${PREFIX}/lib; \
			done; \
		fi; \
	done

	${INSTALL_PROGRAM} ${WRKSRC}/tools/xs-clients/xenstore-* ${STAGEDIR}${PREFIX}/bin

.include <bsd.port.mk>
