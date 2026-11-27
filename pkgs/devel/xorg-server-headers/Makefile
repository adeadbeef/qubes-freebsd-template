PORTNAME=	xorg-server-headers
DISTVERSION=	21.1.25
PORTEPOCH=	1
CATEGORIES=	devel
MASTER_SITES=	XORG/individual/xserver
DISTNAME=	xorg-server-${DISTVERSION}

MAINTAINER=	_deadbeef@tuta.com
COMMENT=	X.Org X server and related programs
WWW=		https://gitlab.freedesktop.org/xorg/xserver

SUB_FILES=	xorg-server-headers.pc
SUB_LIST=	PREFIX=${PREFIX}

LICENSE=	MIT
LICENSE_FILE=	${WRKSRC}/COPYING
BUILD_DEPENDS=	libxcvt>0:x11/libxcvt
LIB_DEPENDS=	libepoxy.so:graphics/libepoxy
#		libudev-devd>0:devel/libudev-devd

USES=		gmake autoreconf libtool:build pkgconfig xorg
USE_XORG=	pixman xorgproto xtrans xshmfence xkbfile xfont2 fontutil xorg-macros

GNU_CONFIGURE=	yes
MAKE_ARGS+=	 SUBDIRS=include
CONFIGURE_ARGS=	--disable-dependency-tracking \
		--disable-selective-werror \
		--disable-libtool-lock \
		--disable-largefile \
		--disable-listen-unix \
		--disable-listen-local \
		--disable-composite \
		--disable-mitshm \
		--disable-xres \
		--disable-record \
		--disable-xv \
		--disable-xvmc \
		--disable-dga \
		--disable-screensaver \
		--disable-xdmcp \
		--disable-xdm-auth-1 \
		--disable-glx \
		--disable-present \
		--disable-xinerama \
		--disable-xf86vidmode \
		--disable-xace \
		--disable-dbe \
		--disable-dpms \
		--disable-config-hal \
		--disable-clientids \
		--disable-linux-acpi \
		--disable-linux-apm \
		--disable-xshmfence \
		--disable-xtrans-send-fds \
		--disable-libdrm \
		--disable-dri \
		--disable-pciaccess \
		--disable-int10-module \
		--disable-glamor

do-install:
	${MKDIR} ${STAGEDIR}${PREFIX}/include/xorg/
	${INSTALL_DATA} \
		${WRKSRC}/include/*.h \
		${WRKSRC}/hw/xfree86/common/*.h \
		${STAGEDIR}${PREFIX}/include/xorg/

post-install:
	${INSTALL_DATA} ${WRKDIR}/xorg-server-headers.pc ${STAGEDIR}${PREFIX}/libdata/pkgconfig/

.include <bsd.port.mk>
