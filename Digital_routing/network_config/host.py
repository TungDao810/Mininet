from mininet.log import setLogLevel, info
from mininet.net import Containernet
from mininet.link import TCLink
from mininet.node import OVSKernelSwitch
from mininet.node import Host
from mininet.node import RemoteController
from mininet.node import Controller
from mininet.node import OVSSwitch
from mininet.topo import Topo
from mininet.cli import CLI
from mininet.net import Mininet

Hosts = 10
h = {}


def run():
    net = Containernet(switch=OVSKernelSwitch, link=TCLink)
    for i in range(1, Hosts+1):
        h[f'{i}'] = net.addHost(
            f'h{i}', cls=Host)

    for i in range(1, Hosts):
        net.addLink(h[f'{i}'], h[f'{i+1}'])
    CLI(net)
    net.stop()


if __name__ == "__main__":
    setLogLevel('info')
    run()
