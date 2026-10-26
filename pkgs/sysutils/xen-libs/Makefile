PORTNAME=	xen-libs
DISTVERSION=	4.19.3
CATEGORIES=	sysutils
MASTER_SITES=	https://downloads.xenproject.org/release/xen/$(DISTVERSION)/
DISTNAME=	xen-${DISTVERSION}

MAINTAINER=	_deadbeef@tuta.com
COMMENT=	Xen libraries for Qubes tools
WWW=		https://xenproject.org
LICENSE=	BSD2CLAUSE

CONFLICTS=	xen-guest-tools

BUILD_DEPENDS=	yajl>0:devel/yajl \
		argp-standalone>0:devel/argp-standalone

USES=		gmake perl5 python:build localbase:ldflags pkgconfig gnome xorg bison
USE_PERL5=	build
USE_GNOME=	glib20
USE_XORG=	pixman
USE_LDCONFIG=	yes

CC=		/usr/bin/cc
MAKE_ARGS=	CC=${CC} clang=yes ARCH=x86_64

HAS_CONFIGURE=	yes
CONFIGURE_ARGS+= --disable-xen \
		--disable-docs \
		--disable-stubdom \
		--disable-tests \
		--disable-seabios \
		--disable-golang \
		--disable-pygrub \
		--disable-qemu-traditional \
		--disable-qemu-xen \

do-build:
	${MAKE_CMD} -C ${WRKSRC}/tools/include ${MAKE_ARGS}

	${MAKE_CMD} -C ${WRKSRC}/tools/libs \
		SUBDIRS-y="toolcore toollog evtchn gnttab call foreignmemory devicemodel ctrl store vchan guest" \
		${MAKE_ARGS}

	${MAKE_CMD} -C ${WRKSRC}/tools \
		SUBDIRS-y="xs-clients" ${MAKE_ARGS}

do-install:
	${MKDIR} ${STAGEDIR}${PREFIX}/include/xen
	${INSTALL_DATA} ${WRKSRC}/tools/include/xen/*.h ${STAGEDIR}${PREFIX}/include/xen
	${INSTALL_DATA} ${WRKSRC}/tools/include/*.h ${STAGEDIR}${PREFIX}/include

	for d in io sys arch-x86 arch-x86/hvm hvm xsm foreign; do \
		${MKDIR} ${STAGEDIR}${PREFIX}/include/xen/"$$d" && \
		for f in ${WRKSRC}/tools/include/xen/"$$d"/*; do \
			if [ -f "$$f" ]; then \
				${INSTALL_DATA} $$f \
					${STAGEDIR}${PREFIX}/include/xen/"$$d"; \
			fi; \
		done \
	done \

	for d in ${WRKSRC}/tools/libs/*; do \
		if [ -d "$$d" ]; then \
			for l in $$(find "$$d" -name 'lib*.so*'); do \
				${INSTALL_LIB} "$$l" ${STAGEDIR}${PREFIX}/lib; \
			done; \
		fi; \
	done

	${INSTALL_PROGRAM} ${WRKSRC}/tools/xs-clients/xenstore-* ${STAGEDIR}${PREFIX}/bin

.include <bsd.port.mk>
