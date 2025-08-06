from mininet.topo import Topo
from mininet.net import Mininet
from mininet.node import RemoteController, OVSKernelSwitch
from mininet.link import TCLink
from mininet.cli import CLI
from mininet.log import setLogLevel




class CustomTreeManual(Topo):
    def build(self):
        switches = {}
        for i in range(1, 22):
            switches[i] = self.addSwitch(f's{i}', protocols='OpenFlow13')


        # Common link parameters
        link_params = dict(cls=TCLink, bw=10, delay='10ms', loss=0.1, max_queue_size=1000)


        # Create hosts and assign IPs in the same subnet (to enable communication)
        host_id = 1
        for sw_id in [3, 4, 5, 6, 8, 9, 10, 11, 13, 14, 15, 16, 18, 19, 20, 21]:
            host_name = f'h{host_id}'
            host_ip = f'10.0.0.{host_id}/24'
            host = self.addHost(host_name, ip=host_ip)
            self.addLink(host, switches[sw_id], **link_params)
            host_id += 1


        # Switch-to-switch connections
        self.addLink(switches[1], switches[2], **link_params)
        self.addLink(switches[1], switches[7], **link_params)
        self.addLink(switches[1], switches[12], **link_params)
        self.addLink(switches[1], switches[17], **link_params)


        self.addLink(switches[2], switches[3], **link_params)
        self.addLink(switches[2], switches[4], **link_params)
        self.addLink(switches[2], switches[5], **link_params)
        self.addLink(switches[2], switches[6], **link_params)


        self.addLink(switches[7], switches[8], **link_params)
        self.addLink(switches[7], switches[9], **link_params)
        self.addLink(switches[7], switches[10], **link_params)
        self.addLink(switches[7], switches[11], **link_params)


        self.addLink(switches[12], switches[13], **link_params)
        self.addLink(switches[12], switches[14], **link_params)
        self.addLink(switches[12], switches[15], **link_params)
        self.addLink(switches[12], switches[16], **link_params)


        self.addLink(switches[17], switches[18], **link_params)
        self.addLink(switches[17], switches[19], **link_params)
        self.addLink(switches[17], switches[20], **link_params)
        self.addLink(switches[17], switches[21], **link_params)


        # Extra redundant links
        self.addLink(switches[17], switches[12], **link_params)
        self.addLink(switches[2], switches[17], **link_params)
        self.addLink(switches[7], switches[2], **link_params)
        self.addLink(switches[12], switches[7], **link_params)




def main():
    setLogLevel('info')
    topo = CustomTreeManual()


    net = Mininet(
        topo=topo,
        controller=lambda name: RemoteController(name, ip='192.168.1.5', port=6653),
        switch=OVSKernelSwitch,
        link=TCLink,
        autoSetMacs=True,
        autoStaticArp=True
    )


    net.start()


    # Print host IPs
    print("\nAssigned Host IPs:")
    for host in net.hosts:
        print(f"{host.name} -> {host.IP()}")


    CLI(net)
    net.stop()
