PORTNAME=	qubes-utils-libs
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

BUILD_DEPENDS=	icu>0:devel/icu

USES=		gmake python:build localbase:ldflags pkgconfig
BINARY_ALIAS=	python3=${PYTHON_CMD}

MAKE_ARGS=	CC=/usr/bin/cc CFLAGS+=-Wno-unused-command-line-argument
# make python3 available in PATH
MAKE_ENV=	PATH="$$PATH:${WRKDIR}/.bin"

do-build:
	${MAKE_ENV} ${MAKE_CMD} -C ${WRKSRC}/qrexec-lib unicode-generator ${MAKE_ARGS}
	${MAKE_ENV} ${MAKE_CMD} -C ${WRKSRC}/qrexec-lib ${MAKE_ARGS}

do-install:
	${MAKE_CMD} -C ${WRKSRC}/qrexec-lib install LIBDIR=${STAGEDIR}${PREFIX}/lib INCLUDEDIR=${STAGEDIR}${PREFIX}/include

.include <bsd.port.mk>
