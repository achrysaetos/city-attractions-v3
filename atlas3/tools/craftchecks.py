from holiday import *
def osaka():
 a=Edition('os')
 q=apply(a,{'kl86721','kl146179'},'os.tsv',notes={'kl86721':'The studio occupies the Toyosaki Nagaya building at 1-7-2 Toyosaki. Check the address on the confirmation if searching for the larger SAORI hall.'})
 a.put('reject','kl146179|The class has a known name and runs in Dotonbori. The seller gives a block marker without an entrance or street number. Rice pounding alone has limited connection to this particular studio.')
 a.put('address','kl86721|1-7-2 Toyosaki, Kita Ward, Osaka')
 a.present("""kl86721|E|21|SAORI Toyosaki Nagaya|SAORI豊崎長屋|Weaving on a loom|Sit at a loom in a Toyosaki row house with the warp already in place. Try a thick yarn against a fine one and build a scarf or table piece without a prescribed pattern.|Reserve a two-hour session taught in Japanese. Check the project and materials first, then use the Toyosaki Nagaya address near Nakazakicho.|"""+q['kl86721']['url']+"""|A named studio and a location-specific class with its own ratings. Preparing the warp in advance leaves time to experiment with the hundreds of yarns and to work a whole piece on the loom.""")
 a.legs2("""Looms and silver in Nakazaki|Book the two-hour Japanese weaving session in Toyosaki. Head southeast toward Nakazakicho Station. Leave time to try the rice balls before a second booking to pattern a ring by hand. For a shorter outing pick just one craft.|kl86721 w6976676 t27989191""")
def hongkong():
 a=Edition('hk')
 q=apply(a,{'kl22655','kl71574'},'hk.tsv',notes={'kl22655':'Use the floating visitor centre at Pier 6 on the Aberdeen side. Lei Tung Station is across the harbor on Ap Lei Chau. Confirm the pier on your ticket.'})
 a.put('rail','kl22655|-')
 a.put('address','kl22655|Pier 6, Aberdeen Fisherman’s Wharf, Aberdeen, Hong Kong Island')
 a.put('reject','kl71574|The message bangle uses familiar shaping, stamping and polishing techniques. No particular material or local design gives this industrial unit a strong advantage for a special trip.')
 a.present("""kl22655|E|22|Aberdeen 1773 boat and houseboat tour|浪遊漁港1773|Life on the water|Wind between the fishing boats in Aberdeen’s sheltered harbor, then step aboard a converted houseboat to see how a family lived and worked on the water.|Allow 15 minutes to find the meeting boat at Pier 6. Choose the houseboat visit when booking. The longer option adds boat noodles from a floating kitchen.|"""+q['kl22655']['url']+"""|The living space aboard the houseboat and the harbor’s fishing fleet give this a different purpose from crossing Victoria Harbour. Two booking sites rate the same program with slightly different options.""")
 a.permits('kl22655|Choose a departure|https://www.kkday.com/zh-hk/product/24165-aberdeen-fishing-village-boat-tour|Look for the hour-long visit, or allow about 90 minutes with noodles. Confirm the boarding point and departure time. The booking scores cover different versions of this outing.')
def singapore():
 a=Edition('sg')
 q=apply(a,{'kl192908'},'sg.tsv')
 a.put('reject','kl192908|A perfumer leads the blending, with teaching in several languages. The marker near Song Lin Building lacks a confirmed studio entrance. Scentopia has a clearer location and a distinct local focus on orchids.')
if __name__=='__main__':osaka();hongkong();singapore()
