
from mininet.cli import CLI
from mininet.topo import Topo
from mininet.node import OVSSwitch
from mininet.node import Controller
from mininet.node import RemoteController
from mininet.node import Host
from mininet.node import OVSKernelSwitch
from mininet.link import TCLink
from mininet.node import OVSSwitch
from mininet.node import Node
from mininet.node import Switch
from mininet.net import Containernet
from mininet.log import setLogLevel, info


class CustomNode (Node):
    def config(net, **params):
        super(CustomNode, net).config(**params)
        net.cmd('sysctl -w net.ipv4.ip_forward=1')

    def terminate(net):
        net.cmd('sysctl -w net.ipv4.ip_forward=0')
        super(CustomNode, net).terminate()


def run():
    net = Containernet(switch=OVSKernelSwitch, link=TCLink)
    # net = Mininet(topo=CustomNet(), switch=OVSKernelSwitch,
    #              link=TCLink, controller=None)

    h1 = net.addHost('h1', cls=Host, ip='192.1.1.20/24',
                     defaultRoute='via 192.1.1.1')
    h2 = net.addHost('h2', cls=Host, ip='192.1.1.21/24',
                     defaultRoute='via 192.1.1.1')
    h3 = net.addHost('h3', cls=Host, ip='192.1.2.20/24',
                     defaultRoute='via 192.1.2.1')
    h4 = net.addHost('h4', cls=Host, ip='192.1.2.21/24',
                     defaultRoute='via 192.1.2.1')

    # Routers
    r1 = net.addDocker(
        'r1',
        dimage="frrouting/frr:latest",
        ip=None,
        # dcmd="bash -c /etc/frr/startup.sh",
        volumes=[
            "/home/tungdao/Mininet/Digital_routing/Router_config/configs/Testing/r1/frr:/etc/frr"]

    )

    r2 = net.addDocker(
        'r2',
        dimage="frrouting/frr:latest",
        ip=None,
        dcmd="bash -c /etc/frr/startup.sh",
        volumes=[
            "/home/tungdao/Mininet/Digital_routing/Router_config/configs/Testing/r2/frr:/etc/frr"]

    )

    r3 = net.addDocker(
        'r3',
        dimage="frrouting/frr:latest",
        ip=None,
        dcmd="bash -c /etc/frr/startup.sh",
        volumes=[
            "/home/tungdao/Mininet/Digital_routing/Router_config/configs/Testing/r3/frr:/etc/frr"]
    )

    r4 = net.addDocker(
        'r4',
        dimage="frrouting/frr:latest",
        ip=None,
        dcmd="bash -c /etc/frr/startup.sh",
        volumes=[
            "/home/tungdao/Mininet/Digital_routing/Router_config/configs/Testing/r4/frr:/etc/frr"]
    )
    r5 = net.addDocker(
        'r5',
        dimage="frrouting/frr:latest",
        ip=None,
        dcmd="bash -c /etc/frr/startup.sh",
        volumes=[
            "/home/tungdao/Mininet/Digital_routing/Router_config/configs/Testing/r5/frr:/etc/frr"]
    )

    '''
        r2 = net.addDocker(
            'r2', ip=None, dimage="frrouting/frr:latest", volumes=["~/Mininet/Digital_routing/Router_config/configs/r2:/etc/frr"])
        r3 = net.addDocker(
            'r3', ip=None, dimage="frrouting/frr:latest", volumes=["~/Mininet/Digital_routing/Router_config/configs/r3:/etc/frr"])
        r4 = net.addDocker(
            'r3', ip=None, dimage="frrouting/frr:latest", volumes=["~/Mininet/Digital_routing/Router_config/configs/r4:/etc/frr"])
        '''
    # Switch
    s1 = net.addSwitch('s1', cls=OVSKernelSwitch)
    s2 = net.addSwitch('s2', cls=OVSSwitch)
    # Set the OVSkernelswitch to standalone mode
    '''
    net['s1'].cmd('ovs-vsctl set-fail-mode s1 standalone')
    net['s1'].cmd('ovs-vsctl del-controller s1')

    net['s2'].cmd('ovs-vsctl set-fail-mode s2 standalone')
    net['s2'].cmd('ovs-vsctl del-controller s2')

    # net['s3'].cmd('ovs-vsctl set-fail-mode s3 standalone')
    # net['s3'].cmd('ovs-vsctl del-controller s3')
    '''
    # Add link between host and switch
    net.addLink(h1, s1, intfName1='h1-eth0',
                params1={'ip': '192.1.1.20/24'}, intfName2='s1-eth0')
    net.addLink(h2, s1, intfName1='h2-eth0',
                params1={'ip': '192.1.1.21/24'}, intfName2='s1-eth1')

    net.addLink(h3, s2, intfName1='h3-eth0',
                params1={'ip': '192.1.2.20/24'}, intfName2='s2-eth0')
    net.addLink(h4, s2, intfName1='h4-eth0',
                params1={'ip': '192.1.2.21/24'}, intfName2='s2-eth1')
    net.addLink(h4, r1, intfName1='h4-eth1', intfName2='r1-eth4')
    '''
        net.addLink(h5, s3, intfName1='h5-eth0',
                     params1={'ip': '192.1.3.20/24'}, intfName2='s3-eth0')
        net.addLink(h6, s3, intfName1='h6-eth0',
                     params1={'ip': '192.1.3.21/24'}, intfName2='s3-eth1')
        '''

    # Add link between switch and router
    net.addLink(r1, s1, intfName1='r1-eth0',
                intfName2='s1-eth3')

    net.addLink(r2, s2, intfName1='r2-eth0',
                params1={'ip': '192.1.2.1/24'}, intfName2='s2-eth3')
    # net.addLink(r3, s3, intfName1='r3-eth0',
    #             intfName2='s3-eth3')

    # Add link between routers

    net.addLink(r1, r2, intfName1='r1-eth1', intfName2='r2-eth1')
    net.addLink(r2, r3, intfName1='r2-eth2', intfName2='r3-eth1')
    net.addLink(r4, r3, intfName1='r4-eth1', intfName2='r3-eth2')
    net.addLink(r4, r5, intfName1='r4-eth2', intfName2='r5-eth1')

    # Set IP adress for routers
    r1.cmd("ip addr add 192.1.1.1/24 brd + dev r1-eth0")
    net['r1'].cmd("ip addr add 192.1.4.1/24 brd + dev r1-eth1")
    net['r2'].cmd("ip addr add 192.1.2.1/24 brd + dev r2-eth0")
    net['r2'].cmd("ip addr add 192.1.4.2/24 brd + dev r2-eth1")
    net['r2'].cmd("ip addr add 192.1.5.1/24 brd + dev r2-eth2")
    net['r3'].cmd("ip addr add 192.1.3.1/24 brd + dev r3-eth0")
    net['r3'].cmd("ip addr add 192.1.5.2/24 brd + dev r3-eth1")
    net['r3'].cmd("ip addr add 192.1.6.1/24 brd + dev r3-eth2")
    net['r4'].cmd("ip addr add 192.0.2.1/24 brd + dev r4-eth1")
    net['r4'].cmd("ip addr add 192.0.2.2/24 brd + dev r5-eth1")
    net.start()

    # Set the OVSkernelswitch to standalone mode
    net['s1'].cmd('ovs-vsctl set-fail-mode s1 standalone')
    net['s1'].cmd('ovs-vsctl del-controller s1')

    net['s2'].cmd('ovs-vsctl set-fail-mode s2 standalone')
    net['s2'].cmd('ovs-vsctl del-controller s2')
    '''
    net['s3'].cmd('ovs-vsctl set-fail-mode s3 standalone')
    net['s3'].cmd('ovs-vsctl del-controller s3')

    # Static routing
    net['r1'].cmd('ip route add 192.1.2.0/24 via 192.1.4.2')
    net['r1'].cmd('ip route add 192.1.3.0/24 via 192.1.4.2')
    net['r1'].cmd('ip route add 192.1.5.0/24 via 192.1.4.2')

    net['r2'].cmd('ip route add 192.1.1.0/24 via 192.1.4.1')
    net['r2'].cmd('ip route add 192.1.3.0/24 via 192.1.5.2')

    net['r3'].cmd('ip route add 192.1.2.0/24 via 192.1.5.1')
    net['r3'].cmd('ip route add 192.1.1.0/24 via 192.1.5.1')
    net['r3'].cmd('ip route add 192.1.4.0/24 via 192.1.5.1')
    '''
    CLI(net)
    net.stop()


if __name__ == "__main__":
    setLogLevel('info')
    run()
