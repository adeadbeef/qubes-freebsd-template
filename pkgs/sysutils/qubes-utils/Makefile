PORTNAME=	qubes-utils
DISTVERSION=	4.2.8
CATEGORIES=	sysutils

USE_GITHUB=	yes
GH_ACCOUNT=	QubesOS
GH_PROJECT=	qubes-linux-utils
GH_TAGNAME=	v${DISTVERSION}

MAINTAINER=	_deadbeef@tuta.com
COMMENT=	Qubes utils libraries
WWW=		https://qubes-os.org
LICENSE=	BSD2CLAUSE

LIB_DEPENDS=	libxenstore.so:sysutils/xen-libs
BUILD_DEPENDS=	xen-libs>0:sysutils/xen-libs

USES=		gmake localbase:ldflags pkgconfig

CFLAGS+=	-DUSE_XENSTORE_H
LDFLAGS+=	-lkvm

MAKE_ARGS=	CC=/usr/bin/cc
MAKE_ENV=	CFLAGS='${CFLAGS}'

do-build:
	${MAKE_ENV} ${MAKE_CMD} -C ${WRKSRC}/qmemman meminfo-writer ${MAKE_ARGS}

do-install:
	${INSTALL_PROGRAM} ${WRKSRC}/qmemman/meminfo-writer ${STAGEDIR}${PREFIX}/bin

.include <bsd.port.mk>
