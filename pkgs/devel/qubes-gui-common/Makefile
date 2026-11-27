PORTNAME=	qubes-gui-common
DISTVERSION=	4.3.1
CATEGORIES=	devel

USE_GITHUB=	yes
GH_ACCOUNT=	QubesOS
GH_PROJECT=	qubes-gui-common
GH_TAGNAME=	v${DISTVERSION}

MAINTAINER=	_deadbeef@tuta.com
COMMENT=	Common files for Qubes GUI - protocol headers
WWW=		https://qubes-os.org
LICENSE=	BSD2CLAUSE

do-build:
do-install:
	${MKDIR} ${STAGEDIR}${PREFIX}/include
	${INSTALL_DATA} ${WRKSRC}/include/*.h ${STAGEDIR}${PREFIX}/include

.include <bsd.port.mk>
