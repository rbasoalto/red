import aiodns
import asyncio
from datetime import datetime
import os
import uuid
import logging

from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel
import httpx

logging.basicConfig(level=os.environ.get("LOG_LEVEL", "INFO"))
logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("httpcore").setLevel(logging.WARNING)

logger = logging.getLogger(__name__)


_HOSTNAME = "appred2.tstgo.cl"
_BASE_PATH = "/phone/v12"
_STOP_CODE = os.environ.get("STOP_CODE", "PA1")
_POLLING_INTERVAL = int(os.environ.get("POLLING_INTERVAL", "5"))


class RedStopPrediction(BaseModel):
    model_config = ConfigDict(alias_generator=to_camel)

    route: str
    license_plate: str
    distance: int


class RedStopInfo(BaseModel):
    model_config = ConfigDict(alias_generator=to_camel)

    predictions: list[RedStopPrediction]


async def run_poll(ip: str) -> RedStopInfo:
    """Run a single poll using the provided IP address"""
    ext = {"sni_hostname": _HOSTNAME}
    logger.debug(f"Running poll for IP {ip}")
    async with httpx.AsyncClient(
        base_url=f"https://{ip}{_BASE_PATH}",
    ) as client:
        response = await client.get(
            "/stopInfo",
            params={
                "stopCode": _STOP_CODE,
                "mode": "3",
                "phoneId": str(uuid.uuid4()),
            },
            headers={
                "phone-id": str(uuid.uuid4()),
                "host": _HOSTNAME,
            },
            extensions=ext,
        )

        return RedStopInfo.model_validate(response.json())


def format_result(result: RedStopInfo):
    preds = sorted(
        result.predictions, key=lambda pred: (pred.route, pred.license_plate)
    )

    buses = [f"{pred.route}[{pred.license_plate}]@{pred.distance}m" for pred in preds]
    return ", ".join(buses)


async def main():
    loop = asyncio.get_running_loop()
    resolver = aiodns.DNSResolver(loop=loop, nameservers=["8.8.8.8", "8.8.4.4"])

    while True:
        try:
            resolved_ips = await resolver.query(_HOSTNAME, "A")
            logger.debug(f"Resolved IPs: {resolved_ips}")

            ips = sorted(str(ip.host) for ip in resolved_ips)

            results = await asyncio.gather(*[run_poll(ip) for ip in ips])
            logger.debug(f"Poll results: {results}")

            print(
                datetime.now().isoformat(),
                "Results by IP:\n"
                + "\n".join(
                    f"* {ip:<15}: {format_result(result)}"
                    for ip, result in zip(ips, results)
                ),
            )
        except Exception as e:
            logger.exception(f"Error: {e}")

        await asyncio.sleep(_POLLING_INTERVAL)


if __name__ == "__main__":
    asyncio.run(main())
