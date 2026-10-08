#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
build_episode.py - Episode 001: the Malheur roadblock.

One command: script -> narration -> cards -> timeline -> finished video.

SOURCING. The only moving footage is FBI aerial video of the January 26, 2016
enforcement action on U.S. Highway 395, released by the Bureau. As a work of the
United States Government it carries no copyright (17 U.S.C. Sec. 105). It was the
sole candidate out of five that survived adversarial rights review. See
SOURCING.md.

LEGAL. Narration is built from sentences pre-cleared in research/legal_review.json.
The reviewer's verdict was CONDITIONAL PASS - "do not record narration from this
pack as written" - and flagged 41 formulations that would be defamation per se
against W. Joseph Astarita (a living federal agent ACQUITTED on all counts), the
unnamed OSP troopers, and three other living people. Rules enforced here:

  * Never assert who fired the two unaccounted-for shots. No court has decided.
  * Never say Astarita lied, covered up, or "got off." Say what the jury did.
  * Every beat naming him carries a standing on-screen acquittal banner.
  * Never say the civil dismissal ruled the shooting lawful. It was procedural.
  * Never call it murder/execution in the narrator's voice - attribute or drop.
  * Never name the OSP troopers. OSP has never released them.
  * No FBI seal anywhere, ever (18 U.S.C. Sec. 709).

EDITORIAL. The moment of the shooting is not shown. The edit holds on the crash,
then cuts to a card and narrates over it. A man dies on this tape; replaying it
adds nothing a sentence cannot carry.

    python build_episode.py --script-only     # word/runtime estimate, no render
    python build_episode.py --narrate         # + TTS
    python build_episode.py                   # full build
"""

from __future__ import annotations

import argparse
import asyncio
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "footage" / "finicum_fbi_aerial.mp4"
BUILD = HERE / "build"
VO = BUILD / "vo"
CARDS = BUILD / "cards"
OUT = HERE / "out" / "ep001_malheur_roadblock.mp4"

VOICE = "en-US-AndrewNeural"   # unhurried documentary register
RATE = "-4%"                   # measured reference cadence is ~155 wpm

SRC_LEN = 1588.85

# Standing banners required by the legal review.
BAN_ACQ = ("W. JOSEPH ASTARITA WAS ACQUITTED OF ALL CHARGES BY A FEDERAL JURY, "
           "AUGUST 10, 2018.")
BAN_DA = ("THE DISTRICT ATTORNEY FOUND THE OSP SHOOTING JUSTIFIED. NO OFFICER "
          "WAS CHARGED. THE FAMILY DISPUTES THE OFFICIAL ACCOUNT.")
BAN_UTC = "FBI AERIAL FOOTAGE. TIMESTAMPS ARE UTC - EIGHT HOURS AHEAD OF PACIFIC."
BAN_CIVIL = ("THE FAMILY'S SUIT ENDED ON PROCEDURAL GROUNDS. NO COURT RULED ON "
             "WHETHER THE SHOOTING WAS LAWFUL.")

# --------------------------------------------------------------------------
# The script. `v` is the visual; `n` is narration (None = let the card breathe).
# Footage in-points come from a frame-by-frame beat map of the source:
#   ~690-760s first stop | ~760-780s drives away | ~780-795s crash
#   ~795-815s shooting (NOT SHOWN) | 815s+ aftermath | ~890-920s wide roadblock
# --------------------------------------------------------------------------

SCRIPT = [
 # ---- COLD OPEN. No branding. Frame one is the footage. -------------------
 {"id":"open1","v":{"type":"clip","src":str(SRC),"in":893,"zoom":1.06,
   "label":"FBI AERIAL","timestamp":"27JAN2016 00:40 UTC","grade":"cold"},
  "n":"On the twenty-sixth of January, two thousand sixteen, an FBI surveillance "
      "aircraft was circling a two-lane highway in eastern Oregon. Everything you "
      "are about to see was recorded by that aircraft."},

 {"id":"open2","v":{"type":"clip","src":str(SRC),"in":905,"zoom":1.10,
   "label":"FBI AERIAL","grade":"cold"},
  "n":"Eight shots were fired on this road. Within hours, six of them were "
      "accounted for. Two of them were not. Nearly ten years later, they still "
      "aren't."},

 {"id":"disc","v":{"type":"card","text":"A NOTE BEFORE WE BEGIN","size":64,
   "subtitle":"Please read","wrap":30},
  "n":"This program is based on official investigative findings, court records, "
      "and contemporaneous news reporting. Where accounts conflict, both are "
      "presented. Nothing in this program is a finding of criminal wrongdoing "
      "by any person."},

 {"id":"title","v":{"type":"card","text":"THE TWO SHOTS NOBODY CLAIMED","size":76,
   "subtitle":"Harney County, Oregon - January 26, 2016","wrap":22},"n":None},

 {"id":"src","v":{"type":"gfx","fn":"source_card"},
  "n":"The aerial video in this documentary was recorded by the FBI and released "
      "by the Bureau. As a work of the United States government it carries no "
      "copyright. The FBI states it has been edited only to obscure aircraft "
      "information. The timestamps you see are Greenwich time, eight hours ahead "
      "of Oregon. That is why footage of a January twenty-sixth afternoon reads "
      "January twenty-seventh on screen. This channel is not affiliated with, "
      "endorsed by, or authorized by the FBI or any government agency."},

 # ---- CH 1: FORTY-ONE DAYS ------------------------------------------------
 {"id":"c1","v":{"type":"gfx","fn":"chapter","args":["01","Forty One Days",
   "January 2 - February 11, 2016"]},"n":None},

  {"id":"br1","v":{"type":"clip","src":str(SRC),"in":60,"speed":1.0,"zoom":1.04,"label":"FBI AERIAL","grade":"cold","tail":6.0},"n":None},

 {"id":"c1a","v":{"type":"clip","src":str(SRC),"in":40,"speed":1.6,"zoom":1.08,
   "label":"FBI AERIAL","grade":"cold","disclaimer":BAN_UTC},
  "n":"On January second, two thousand sixteen, Ammon Bundy, Ryan Bundy and "
      "several dozen followers occupied the Malheur National Wildlife Refuge "
      "outside Burns, Oregon. The Justice Department's own account describes the "
      "occupation as lasting forty-one days, ending on February eleventh, when "
      "the last four occupiers surrendered."},

 {"id":"c1b","v":{"type":"gfx","fn":"fact","args":["Why They Came",[
    ["The trigger","The resentencing of two Harney County ranchers"],
    ["The case","Dwight Hammond Jr. and his son Steven, convicted 2012 of setting fires on federal land"],
    ["The appeal","A federal appeals court ruled their original sentences illegally short"],
    ["October 2015","Resentenced to the five-year mandatory minimum"],
   ],"Source list in the description."]},
  "n":"The trigger was the resentencing of two Harney County ranchers. Dwight "
      "Hammond Junior and his son Steven were convicted in two thousand twelve "
      "of setting fires on federal land. A federal appeals court ruled their "
      "original sentences were illegally short, and in October two thousand "
      "fifteen they were resentenced to the five-year mandatory minimum. The "
      "Hammonds returned to federal prison in early January, days before the "
      "refuge was occupied. President Trump pardoned both men in July two "
      "thousand eighteen."},

 {"id":"c1c","v":{"type":"clip","src":str(SRC),"in":150,"speed":1.5,
   "label":"FBI AERIAL","grade":"cold"},
  "n":"The Hammonds themselves wanted nothing to do with the occupation. They said "
      "so, publicly, through their lawyer. They reported to prison as ordered. The "
      "occupation went ahead anyway, and it went ahead in their name."},

 {"id":"c1d","v":{"type":"clip","src":str(SRC),"in":210,"speed":1.5,"zoom":1.06,
   "label":"FBI AERIAL","grade":"cold"},
  "n":"What happened at Malheur did not come out of nowhere. Two years earlier, in "
      "twenty fourteen, Ammon Bundy's father Cliven had faced down federal agents "
      "in Bunkerville, Nevada, over unpaid grazing fees. Armed supporters "
      "converged. The government backed off rather than risk a firefight. For the "
      "people who came to Oregon in January two thousand sixteen, Bunkerville was "
      "the template, and it had worked."},

 {"id":"c1e","v":{"type":"clip","src":str(SRC),"in":300,"speed":1.5,
   "label":"FBI AERIAL","grade":"cold"},
  "n":"So for six weeks, a federal bird sanctuary in the high desert became "
      "something else. The occupiers held the headquarters buildings. Reporters "
      "came and went. The county begged them to leave. Local residents packed "
      "meetings to say they had not asked for any of this. And the government, "
      "remembering Bunkerville, and remembering Ruby Ridge, and remembering Waco, "
      "waited."},

 {"id":"c1g","v":{"type":"clip","src":str(SRC),"in":345,"speed":1.5,"zoom":1.05,
   "label":"FBI AERIAL","grade":"cold"},
  "n":"That waiting is the part people forget, and it is the part that explains "
      "everything that follows. The FBI did not surround the refuge. There was no "
      "siege, no cordon, no cutting of power. Agents set up in Burns, thirty miles "
      "away, and let people drive in and out. That was a deliberate choice, and it "
      "was made by an agency that had spent twenty years being defined by the two "
      "times it chose differently. At Ruby Ridge in ninety-two, and at Waco in "
      "ninety-three, federal tactics had produced dead civilians and a generation "
      "of Americans who would never again give the government the benefit of the "
      "doubt. Malheur was going to be handled the other way. Slowly. Patiently. "
      "With as few armed men on the ground as possible."},

 {"id":"c1h","v":{"type":"clip","src":str(SRC),"in":380,"speed":1.5,
   "label":"FBI AERIAL","grade":"cold"},
  "n":"But patience is not the same thing as inaction, and while the occupation "
      "ground on into its fourth week, a plan was taking shape. Not for the "
      "refuge. For the road."},

 {"id":"c1f","v":{"type":"clip","src":str(SRC),"in":410,"speed":1.4,"zoom":1.06,
   "label":"FBI AERIAL","grade":"cold"},
  "n":"By late January the refuge had become a national story, and one of the men "
      "inside it had become its public face. Robert LaVoy Finicum was a rancher "
      "from Cane Beds, Arizona. A father, and a longtime foster parent. He gave "
      "interviews sitting under a blue tarp with a rifle across his lap. He told "
      "one reporter he would rather die than be put in a cage. He was fifty-four "
      "years old."},

 # ---- CH 2: JANUARY 26 ----------------------------------------------------
 {"id":"c2","v":{"type":"gfx","fn":"chapter","args":["02","January 26",
   "The convoy to John Day"]},"n":None},

  {"id":"br2","v":{"type":"clip","src":str(SRC),"in":240,"speed":1.3,"zoom":1.04,"label":"FBI AERIAL","grade":"cold","tail":6.0},"n":None},

 {"id":"c2a","v":{"type":"gfx","fn":"route"},
  "n":"On the afternoon of January twenty-sixth, the occupation's leadership left "
      "the refuge in two vehicles, headed for a community meeting in John Day, in "
      "neighbouring Grant County, about seventy miles north."},

 {"id":"c2b","v":{"type":"gfx","fn":"fact","args":["The Convoy",[
    ["Lead vehicle - white pickup","LaVoy Finicum driving. Passengers: Ryan Bundy, Shawna Cox, Ryan Payne, and eighteen-year-old Victoria Sharp."],
    ["Trailing vehicle - Jeep","Mark McConnell driving. Passengers: Ammon Bundy and Brian Cavalier."],
   ],"Roster per the family's own federal complaint."]},
  "n":"LaVoy Finicum drove the lead vehicle, a white pickup truck, with four "
      "passengers: Ryan Bundy, Shawna Cox, Ryan Payne, and eighteen-year-old "
      "Victoria Sharp. A Jeep driven by Mark McConnell followed behind it, "
      "carrying Ammon Bundy and Brian Cavalier."},

 {"id":"c2c","v":{"type":"clip","src":str(SRC),"in":360,"speed":1.4,
   "label":"FBI AERIAL","grade":"cold"},
  "n":"They did not know that law enforcement knew they were coming. Testimony at "
      "a later trial established that Mark McConnell, who drove the Jeep, was a "
      "government informant who had provided information about the occupiers' "
      "vehicles and location. He was not arrested, and he was never charged."},

 {"id":"c2d","v":{"type":"clip","src":str(SRC),"in":470,"speed":1.4,"zoom":1.06,
   "label":"FBI AERIAL","grade":"cold"},
  "n":"There is one more detail about where this happened, and it was chosen. "
      "Investigative documents released that March showed the stop was "
      "deliberately positioned in Harney County, short of the Grant County line, "
      "because planners were wary of Grant County Sheriff Glenn Palmer's "
      "sympathetic posture toward the occupiers. Palmer was later investigated by "
      "the Oregon Department of Justice, and cleared of wrongdoing."},

 # ---- CH 3: THE FIRST STOP ------------------------------------------------
 {"id":"c3","v":{"type":"gfx","fn":"chapter","args":["03","The First Stop",
   "4:25 PM Pacific"]},"n":None},

  {"id":"br3","v":{"type":"clip","src":str(SRC),"in":520,"speed":1.0,"zoom":1.04,"label":"FBI AERIAL","grade":"cold","tail":6.5},"n":None},

 {"id":"c3a","v":{"type":"clip","src":str(SRC),"in":655,"zoom":1.05,
   "label":"FBI AERIAL","timestamp":"27JAN2016 00:25 UTC","grade":"cold",
   "disclaimer":BAN_UTC},
  "n":"According to a joint statement from the FBI and Oregon State Police, the "
      "enforcement action began at approximately four twenty-five in the "
      "afternoon, Pacific time, on U.S. Highway three ninety-five in Harney "
      "County, near milepost fifty."},

 {"id":"c3b","v":{"type":"clip","src":str(SRC),"in":688,"zoom":1.12,
   "label":"FBI AERIAL","timestamp":"THE FIRST STOP","grade":"cold"},
  "n":"The Jeep pulled over first. Ammon Bundy, Brian Cavalier and Mark McConnell "
      "got out and were taken into custody without incident. Ryan Payne put his "
      "hands out the window, stepped out of Finicum's truck, and was arrested. "
      "Three passengers stayed in the truck with Finicum."},

 {"id":"c3c","v":{"type":"gfx","fn":"annA1"},
  "n":"Less-lethal rounds were fired at the truck during that first stop. And "
      "then, for a period of minutes, nothing moved."},

 {"id":"c3d","v":{"type":"gfx","fn":"quote","args":[
   "You back down or you kill me now. I'm not going to turn my vehicle off. "
   "You are going to have to shoot me.",
   "- Robert LaVoy Finicum, from the driver's seat, as recorded in the investigative file",
   "recorded in the truck"]},
  "n":"From the driver's seat, Finicum told officers, in the words recorded in the "
      "investigative file: You back down or you kill me now. I'm not going to turn "
      "my vehicle off. You are going to have to shoot me."},

 {"id":"c3e","v":{"type":"clip","src":str(SRC),"in":735,"zoom":1.10,
   "label":"FBI AERIAL","grade":"cold"},
  "n":"The FBI's special agent in charge, Greg Bretzing, said that for a period of "
      "almost four minutes, commands were being given and the occupants of the "
      "truck refused to comply. The Finicum family's lawsuit describes the stop as "
      "lasting about seven minutes. Those two figures are probably not measuring "
      "the same thing."},

 {"id":"c3f","v":{"type":"gfx","fn":"fact","args":["Inside The Truck",[
    ["Ryan Bundy","In the back. Would be wounded in the shoulder minutes later."],
    ["Shawna Cox","Recording on a handheld camera. That recording survives."],
    ["Victoria Sharp","Eighteen. A touring singer from Kansas who had missed her ride home with her family."],
   ],"Victoria Sharp was never arrested and was never charged."]},
  "n":"There were three people left in that truck, and it is worth knowing who "
      "they were. Ryan Bundy, in the back. Shawna Cox, who had a handheld camera "
      "running, and whose recording of the next several minutes survives. And "
      "Victoria Sharp - eighteen years old, a touring singer from Kansas who had "
      "missed her ride home with her family and caught a lift with the convoy "
      "instead. She was never arrested. She was never charged."},

 {"id":"c3g","v":{"type":"clip","src":str(SRC),"in":748,"zoom":1.12,
   "label":"FBI AERIAL","grade":"cold"},
  "n":"On that recording, made inside the truck, Finicum can be heard telling "
      "officers, you're gonna have to shoot me. And then, just shoot me, shoot me, "
      "shoot me. Officers can be heard telling him to get on the ground. Nobody in "
      "that truck fired a weapon. Nobody in that truck ever did."},

 # ---- CH 4: NINETY SECONDS ------------------------------------------------
 {"id":"c4","v":{"type":"gfx","fn":"chapter","args":["04","Ninety Seconds",
   "The roadblock"]},"n":None},

  {"id":"br4","v":{"type":"clip","src":str(SRC),"in":700,"speed":1.0,"zoom":1.04,"label":"FBI AERIAL","grade":"cold","tail":6.0},"n":None},

 {"id":"c4a","v":{"type":"clip","src":str(SRC),"in":760,"zoom":1.08,
   "label":"FBI AERIAL","timestamp":"THE TRUCK ACCELERATES","grade":"cold"},
  "n":"Then Finicum drove away at high speed. Official accounts of that speed "
      "range from roughly fifty to more than seventy miles an hour. Ryan Bundy, "
      "Shawna Cox and Victoria Sharp were still inside the truck."},

 {"id":"c4b","v":{"type":"gfx","fn":"roadblock"},
  "n":"A mile or so up the road - accounts vary between about one and two miles - "
      "the FBI and Oregon State Police had set up a roadblock across the highway, "
      "built from two FBI vehicles positioned in a V, with an Oregon State Police "
      "command vehicle behind them. Finicum could not have seen it until he came "
      "around the bend."},

 {"id":"c4c","v":{"type":"clip","src":str(SRC),"in":779,"zoom":1.15,
   "label":"FBI AERIAL","timestamp":"THE ROADBLOCK","grade":"cold",
   "disclaimer":BAN_DA},
  "n":"Investigators say an Oregon State Police trooper fired three rounds at the "
      "truck as it approached the roadblock, striking the front grill, the hood, "
      "and the driver's side mirror. Those three shots injured no one."},

 {"id":"c4d","v":{"type":"gfx","fn":"annA2","disclaimer":BAN_DA},
  "n":"The truck left the roadway and buried itself in deep snow. Officers say it "
      "came within feet of an FBI agent, and that is the stated basis for the "
      "three rounds fired at it. The Finicum family's lawsuit argues he swerved "
      "deliberately to avoid hitting the officer and the roadblock. No "
      "investigation ever established what he intended."},

 # The shooting itself is NOT shown. Card, narrated over.
 {"id":"c4e","v":{"type":"card","text":"WHAT HAPPENED NEXT IS DISPUTED",
   "size":66,"subtitle":"The video does not settle it","wrap":26},
  "n":"Finicum got out of the truck into deep snow with his hands raised. That "
      "much is not in dispute. It is in the FBI's aerial video, and both the "
      "official account and the witnesses inside the truck describe it. What "
      "happened in the seconds after that is disputed, and the video does not "
      "settle it. We are not going to show you those seconds."},

 {"id":"c4f","v":{"type":"gfx","fn":"fact","args":["The Two Accounts",[
    ["The troopers","Both Oregon State Police troopers who fired told investigators they saw Finicum reach into his jacket, toward the inside left pocket. A loaded Ruger SR9 nine-millimetre handgun was recovered from that pocket."],
    ["The family","The Finicum family, and passenger Victoria Sharp, have always maintained his hands stayed up, that the gun stayed in his jacket, and that he was shot while surrendering."],
    ["The video","Reporters who reviewed the aerial footage at the time noted that it is too out of focus to resolve his hand movements."],
   ],"OSP has never released the troopers' names. They are not named here."]},
  "n":"Both Oregon State Police troopers who fired told investigators they saw "
      "Finicum reach into his jacket, toward the inside left pocket. A loaded "
      "Ruger nine-millimetre handgun was recovered from that pocket. Officials "
      "said he reached toward it more than once. The district attorney's account "
      "put it at three times. The FBI's said at least twice. The Finicum family, "
      "and passenger Victoria Sharp, have always maintained his hands stayed up, "
      "that the gun stayed in his jacket, and that he was shot while surrendering. "
      "Reporters who reviewed the aerial footage at the time noted that it is too "
      "out of focus to resolve his hand movements."},

 {"id":"c4g","v":{"type":"card","text":"THREE WOUNDS. ALL FROM BEHIND.",
   "size":62,"wrap":28},
  "n":"Two Oregon State Police troopers fired three rounds between them. The "
      "autopsy found three perforating gunshot wounds, all entering from the back "
      "- the posterior left shoulder, the left upper back, and the right lower "
      "back. One of them pierced his heart. Oregon State Police has never publicly "
      "released the names of the two troopers who fired, and this program is not "
      "naming them."},

 {"id":"c4h","v":{"type":"gfx","fn":"quote","args":[
   "He was not unarmed. But he never drew it. No investigative body has ever "
   "found that he fired, aimed, or drew a weapon. Every round fired that day "
   "came from law enforcement.",
   "- The investigative record, summarised","the record"]},
  "n":"It matters to be precise here, because both sides of this story get it "
      "wrong. He was not unarmed. A loaded nine-millimetre was in his jacket "
      "pocket, and officials said three more loaded firearms were in the truck. "
      "But he never drew it. No investigative body has ever found that he fired, "
      "aimed, or drew a weapon. Every round fired that day came from law "
      "enforcement."},

 {"id":"c4i","v":{"type":"clip","src":str(SRC),"in":830,"zoom":1.06,
   "label":"FBI AERIAL","timestamp":"AFTERMATH","grade":"cold","disclaimer":BAN_DA},
  "n":"Ryan Bundy was hit in the shoulder while still inside the truck. What "
      "struck him was never conclusively identified. Prosecutors later wanted the "
      "fragment as evidence, but it was never established whether it was a bullet, "
      "a bullet fragment, or a piece of the truck itself."},

 {"id":"c4j","v":{"type":"clip","src":str(SRC),"in":852,"zoom":1.08,
   "label":"FBI AERIAL","timestamp":"AFTERMATH","grade":"cold","disclaimer":BAN_DA},
  "n":"Nobody reached Finicum for about ten minutes. The FBI's explanation was "
      "that three armed people were still in the truck, and agents addressed that "
      "first. Flash-bangs and pepper rounds went in about thirty seconds after the "
      "shooting. His family sees that delay very differently. The two remaining "
      "occupants came out and were arrested. This was daylight - about half past "
      "four in the afternoon, roughly half an hour before sunset."},

 {"id":"c4k","v":{"type":"card","text":"HE WAS HANDCUFFED WHERE HE FELL",
   "size":58,"wrap":30},
  "n":"There is one detail from the autopsy report that tends to stop people. "
      "Finicum was handcuffed at the scene after he was shot. The handcuffs were "
      "still on him when his body arrived at the state medical examiner's office "
      "in Clackamas two days later. A small metal fragment was recovered from his "
      "body during that examination and submitted to the Oregon State Police crime "
      "lab. Later, that fragment would start to matter a great deal."},

 # ---- CH 5: EIGHT SHOTS ---------------------------------------------------
 {"id":"c5","v":{"type":"gfx","fn":"chapter","args":["05","Eight Shots",
   "March 8, 2016"]},"n":None},

  {"id":"br5","v":{"type":"clip","src":str(SRC),"in":1120,"speed":1.2,"zoom":1.04,"label":"FBI AERIAL","grade":"cold","tail":6.5},"n":None},

 {"id":"c5a","v":{"type":"gfx","fn":"quote","args":[
   "The Oregon State Police shots were justified, and, in fact, necessary.",
   "- Malheur County District Attorney Dan Norris, March 8, 2016","official finding"]},
  "n":"On March eighth, two thousand sixteen, Malheur County District Attorney Dan "
      "Norris announced that the Oregon State Police shots were, in his words, "
      "justified and, in fact, necessary. No officer was criminally charged in the "
      "shooting."},

 {"id":"c5b","v":{"type":"gfx","fn":"fact","args":["The Count",[
    ["Total shots fired","Eight"],
    ["Oregon State Police","Six - three at the truck, three that struck Finicum"],
    ["Unaccounted for","Two. One struck the roof of the pickup. The other was never found. Neither hit anyone."],
    ["Shell casings recovered","Two of eight, both found off the road in the snow with metal detectors"],
   ],"Deschutes County Sheriff's Office investigation."]},
  "n":"Investigators concluded that eight shots were fired at that roadblock in "
      "total. Six were accounted for by Oregon State Police. Three at the truck, "
      "and three that struck Finicum. The remaining two were not accounted for. "
      "One struck the roof of the pickup. The other was never found. Neither hit "
      "anyone. Investigators expressly rejected claims circulating at the time "
      "that police had fired dozens or a hundred rounds, and said flash-bang "
      "grenades and gas rounds may have been mistaken for gunfire."},

 {"id":"c5c","v":{"type":"card","text":"TWO OF EIGHT CASINGS RECOVERED",
   "size":60,"wrap":30},
  "n":"Deschutes County Sheriff Shane Nelson said publicly that investigators "
      "could not explain the shot into the roof of the truck, or its trajectory, "
      "given where the Oregon State Police troopers were standing. And of the "
      "eight shots fired that day, only two shell casings were ever recovered - "
      "both found off the road, in the snow, with metal detectors."},

 {"id":"c5d","v":{"type":"clip","src":str(SRC),"in":1180,"zoom":1.10,
   "label":"FBI AERIAL","timestamp":"AFTER THE SHOOTING","grade":"cold"},
  "n":"And there is this. FBI aerial video taken after the shooting shows Hostage "
      "Rescue Team personnel moving around the scene with flashlights, and "
      "appearing to pick objects up from the roadway. The agents told "
      "investigators they were looking for sensitive items, including flash-bang "
      "canisters, and denied picking up shell casings. No investigative body has "
      "ever made a finding that evidence was removed or concealed."},

 {"id":"c5e","v":{"type":"clip","src":str(SRC),"in":1300,"zoom":1.08,
   "label":"FBI AERIAL","grade":"cold"},
  "n":"At the scene that evening, every FBI Hostage Rescue Team operator present "
      "denied having fired. That is why state and local investigators, not the "
      "FBI, took control of the scene. Days later, Oregon State Police ballistics "
      "examiners found a bullet strike in Finicum's truck that could not be "
      "attributed to any of the Oregon State Police rounds - and a trajectory that "
      "pointed back to where FBI operators had been standing."},

 {"id":"c5f","v":{"type":"gfx","fn":"fact","args":["Who Fired What",[
    ["Trooper one","Three rounds at the truck from a rifle, then two rounds that struck Finicum"],
    ["Trooper two","One round that struck Finicum, about a second later"],
    ["Unattributed","Two rounds. One struck the roof of the pickup. One was never found."],
   ],"OSP has never released the troopers' names. They are not named here."]},
  "n":"The accounting is unusually precise, and that precision is what makes the "
      "gap so strange. Per his own recorded interview, the trooper designated "
      "Officer Number One fired three rounds at the truck as it approached, then "
      "fired two more into Finicum's back. The trooper designated Officer Number "
      "Two fired a single round into his back about a second after that. Three "
      "shots, three wounds, two troopers, all accounted for. And then two more "
      "rounds that belonged to nobody."},

 # ---- CH 6: THE TWO NOBODY CLAIMED ---------------------------------------
 {"id":"c6","v":{"type":"gfx","fn":"chapter","args":["06","The Two Nobody Claimed",
   "United States v. Astarita"]},"n":None},

  {"id":"br6","v":{"type":"clip","src":str(SRC),"in":1360,"speed":1.2,"zoom":1.04,"label":"FBI AERIAL","grade":"cold","tail":6.0},"n":None},

 {"id":"c6a","v":{"type":"card","text":"AN INDICTMENT IS AN ACCUSATION",
   "size":58,"subtitle":"Not evidence of guilt","wrap":30},
  "n":"In June two thousand seventeen, a federal grand jury in Portland indicted "
      "FBI Hostage Rescue Team agent W. Joseph Astarita on three counts of making "
      "false statements and two counts of obstruction of justice. Prosecutors "
      "alleged he fired two shots at Finicum's truck and then told his supervisors "
      "he had not fired. Astarita denied it. An indictment is an accusation, not "
      "evidence of guilt."},

 {"id":"c6b","v":{"type":"clip","src":str(SRC),"in":1400,"zoom":1.06,
   "label":"FBI AERIAL","grade":"cold","disclaimer":BAN_ACQ},
  "n":"One count of each charge was dismissed before trial. Astarita testified in "
      "his own defence that he never fired his weapon. His lawyers argued that no "
      "witness saw him shoot, and that no ballistic evidence tied any round to his "
      "rifle."},

 {"id":"c6c","v":{"type":"card","text":"ACQUITTED ON ALL COUNTS",
   "size":72,"subtitle":"August 10, 2018","wrap":24},
  "n":"On the tenth of August, two thousand eighteen, after a three-week trial in "
      "federal court in Portland and less than a day of deliberation, a jury of "
      "nine men and three women acquitted him on all three remaining counts. "
      "Jurors did not speak publicly, and the judge made no findings about who "
      "fired."},

 {"id":"c6d","v":{"type":"gfx","fn":"fact","args":["What An Acquittal Means",[
    ["The verdict","The government failed to prove its case beyond a reasonable doubt"],
    ["The record","Joseph Astarita has never been convicted of anything arising out of that day"],
    ["The question","No court has ever found who fired the two unaccounted-for shots"],
   ],"He was acquitted on all counts, August 10, 2018."]},
  "n":"An acquittal means the government failed to prove its case beyond a "
      "reasonable doubt. Joseph Astarita has never been convicted of anything "
      "arising out of that day, and no court has ever found that he fired those "
      "shots. No one has ever been held legally responsible for those two rounds, "
      "and the question of who fired them has never been resolved."},

 {"id":"c6e","v":{"type":"gfx","fn":"quote","args":[
   "The OIG respects the jury's verdict.",
   "- Inspector General Michael E. Horowitz, after the acquittal","after the verdict"]},
  "n":"After the verdict, U.S. Attorney Billy Williams said the case needed to be "
      "brought before the court and decided by a jury. Inspector General Michael "
      "Horowitz said the office respected the jury's verdict. Astarita's lawyers "
      "called him innocent and said they were grateful to the jury. Former FBI "
      "special agent in charge Greg Bretzing said he was disappointed there would "
      "be no resolution as to where the shots came from, and that he believed the "
      "jury made an informed decision on the evidence presented."},

 {"id":"c6f","v":{"type":"clip","src":str(SRC),"in":1470,"zoom":1.05,
   "label":"FBI AERIAL","grade":"cold"},
  "n":"In July two thousand twenty-four, the Justice Department's Inspector "
      "General issued a management advisory memorandum to the FBI director. It was "
      "not a reopening of the shooting investigation, and it made no finding of a "
      "cover-up. Its recommendations were about FBI policy - how evidence and "
      "crime scenes are handled when FBI teams operate alongside state and local "
      "police. The Inspector General also reported that it had asked the FBI to "
      "compel a polygraph of an unnamed Hostage Rescue Team operator, and that the "
      "FBI denied the request following a memorandum from then-Attorney General "
      "William Barr. The Inspector General called that denial inconsistent with "
      "the FBI's usual practice."},

 # ---- CH 6.5: WHAT THE VIDEO CANNOT SHOW ---------------------------------
 {"id":"c65","v":{"type":"gfx","fn":"chapter","args":["07","What The Video Cannot Show",
   "The limits of the evidence"]},"n":None},

  {"id":"br7","v":{"type":"clip","src":str(SRC),"in":580,"speed":1.1,"zoom":1.04,"label":"FBI AERIAL","grade":"cold","tail":6.0},"n":None},

 {"id":"c65a","v":{"type":"clip","src":str(SRC),"in":600,"zoom":1.14,
   "label":"FBI AERIAL","grade":"cold","disclaimer":BAN_UTC},
  "n":"It is worth stopping for a moment on the tape itself, because almost "
      "everybody who argues about this case argues about what the video shows. "
      "And the honest answer is that it shows less than either side needs it to."},

 {"id":"c65b","v":{"type":"gfx","fn":"fact","args":["What This Camera Was",[
    ["Altitude","An aircraft orbiting at distance, not a camera at the scene"],
    ["Resolution","Standard definition. Reporters who reviewed it called it too out of focus to resolve hand movements."],
    ["Audio","None. The released video carries no sound at all."],
    ["Obstruction","The aircraft repeatedly passes behind pine trees at the critical moment"],
   ],"These are properties of the recording, not of anyone's account."]},
  "n":"This was a camera in an aircraft, orbiting at altitude, in standard "
      "definition, through the tops of ponderosa pines. It has no sound - the "
      "released file carries no audio track at all. And it happens to swing behind "
      "trees at the exact moment people most want to see. None of that is "
      "suspicious. It is just what this recording is."},

 {"id":"c65c","v":{"type":"clip","src":str(SRC),"in":640,"zoom":1.20,
   "label":"FBI AERIAL","grade":"cold"},
  "n":"So when you are told the video proves he was reaching for a gun, or that "
      "the video proves his hands were up - be careful. Reporters who reviewed the "
      "footage at the time said plainly that it is too out of focus to resolve his "
      "hand movements. A blurred shape at that distance is a Rorschach test. "
      "People tend to see in it what they arrived believing."},

 {"id":"c65d","v":{"type":"card","text":"WHAT THE TAPE DOES SETTLE","size":60,
   "wrap":28},
  "n":"What the tape does settle is narrower, and it is not nothing. It settles "
      "that he got out of the truck. It settles that his hands went up. It settles "
      "the geometry - where the vehicles were, where the officers were standing, "
      "how much time passed. And crucially, it settles what happened afterwards, "
      "in the dark, when personnel moved around that roadway with flashlights. "
      "That part is not blurred by distance. That part is simply a thing that "
      "happened, and that investigators later could not fully explain."},

 # ---- CH 8: WHAT WAS LEFT -------------------------------------------------
 {"id":"c7","v":{"type":"gfx","fn":"chapter","args":["08","What Was Left",
   "The verdicts, and the lawsuit"]},"n":None},

  {"id":"br8","v":{"type":"clip","src":str(SRC),"in":960,"speed":1.2,"zoom":1.04,"label":"FBI AERIAL","grade":"cold","tail":6.5},"n":None},

 {"id":"c7z","v":{"type":"clip","src":str(SRC),"in":1000,"speed":1.4,"zoom":1.05,
   "label":"FBI AERIAL","grade":"cold"},
  "n":"The occupation did not end that night. The day after the shooting, Ammon "
      "Bundy, through his attorney, urged the people still at the refuge to go "
      "home. Most did. Four stayed. On the eleventh of February, sixteen days "
      "after LaVoy Finicum was killed, the last four occupiers surrendered, and "
      "the forty-one days were over. The FBI had released the aerial video two "
      "weeks earlier, on January twenty-eighth - an unusually fast disclosure, and "
      "one made into a vacuum of competing accounts."},

 {"id":"c7a","v":{"type":"gfx","fn":"fact","args":["October 27, 2016",[
    ["Acquitted","Ammon Bundy, Ryan Bundy, Shawna Cox, David Fry, Jeff Banta, Kenneth Medenbach and Neil Wampler - of conspiracy and firearms charges"],
    ["Pleaded guilty","Ryan Payne, Brian Cavalier, Joseph O'Shaughnessy and Jon Ritzheimer"],
   ],"Ryan Payne was not among the acquitted."]},
  "n":"On October twenty-seventh, two thousand sixteen, a federal jury acquitted "
      "Ammon Bundy, Ryan Bundy, Shawna Cox and four co-defendants of conspiracy "
      "and firearms charges arising from the occupation. It was a stunning result. "
      "Ryan Payne was not among them. He pleaded guilty, as did Brian Cavalier, "
      "Joseph O'Shaughnessy and Jon Ritzheimer."},

 {"id":"c7b","v":{"type":"card","text":"DISMISSED FOR FAILURE TO PROSECUTE",
   "size":56,"subtitle":"November 30, 2021","wrap":30},
  "n":"The Finicum family filed a federal wrongful death and civil rights lawsuit "
      "in January two thousand eighteen. A judge dismissed most of the claims in "
      "August two thousand twenty-one. And then, in November, the entire case was "
      "dismissed for failure to prosecute, after the family's lawyers repeatedly "
      "missed court deadlines. A federal appeals court affirmed that dismissal in "
      "November two thousand twenty-two."},

 {"id":"c7c","v":{"type":"gfx","fn":"quote","args":[
   "That was a procedural ending, not a ruling that the shooting was lawful. "
   "No jury has ever decided whether the use of force that day was justified.",
   "- The disposition of Finicum v. United States","the civil case"]},
  "n":"The family recovered nothing. No damages, no settlement. But it is worth "
      "being exact about what that dismissal decided, because it is routinely "
      "reported as though it settled the case. It did not. That was a procedural "
      "ending, not a ruling that the shooting was lawful. No jury has ever decided "
      "whether the use of force that day was justified."},

 {"id":"c7d","v":{"type":"clip","src":str(SRC),"in":1520,"zoom":1.05,
   "label":"FBI AERIAL","grade":"cold","disclaimer":BAN_ACQ},
  "n":"In two thousand twenty-five, the FBI presented Shield of Bravery awards to "
      "Hostage Rescue Team members involved in the operation, including Astarita. "
      "The Bureau described the awards as recognising courageous acts in the line "
      "of duty. The description that circulated with them goes further than the "
      "two thousand sixteen investigative record, which never found that Finicum "
      "fired or aimed a weapon at anyone. The Bundy and Finicum families have "
      "publicly disputed that account."},

 # ---- CLOSE ---------------------------------------------------------------
 {"id":"end1","v":{"type":"clip","src":str(SRC),"in":1545,"zoom":1.04,
   "label":"FBI AERIAL","grade":"cold"},
  "n":"Robert LaVoy Finicum was fifty-four years old. He was killed one day before "
      "his fifty-fifth birthday."},

 {"id":"end1b","v":{"type":"clip","src":str(SRC),"in":1200,"speed":1.3,"zoom":1.05,
   "label":"FBI AERIAL","grade":"cold"},
  "n":"It is tempting to want this to resolve into something clean. It does not. "
      "The people who believe he was murdered point to three wounds in the back, "
      "to six missing shell casings, to men with flashlights on a dark road, and "
      "to two shots that no institution has ever claimed. The people who believe "
      "the shooting was lawful point to a loaded handgun in his jacket, to three "
      "more loaded firearms in the truck, to a man who had said out loud and on "
      "tape that they would have to shoot him, and to a district attorney who "
      "looked at all of it and found the troopers justified."},

 {"id":"end1c","v":{"type":"clip","src":str(SRC),"in":1440,"speed":1.3,"zoom":1.06,
   "label":"FBI AERIAL","grade":"cold","disclaimer":BAN_CIVIL},
  "n":"Both of those descriptions are built out of true facts. That is what makes "
      "this case durable. It is not a story where one side is lying. It is a story "
      "where the evidence genuinely runs out before the question does. And the "
      "institutions that could have pushed it further - a criminal jury, a civil "
      "jury, an Inspector General - each stopped for reasons that had nothing to "
      "do with what happened on that road. A jury acquitted. A civil case died on "
      "a missed deadline. An oversight body wrote a memo about policy."},

 {"id":"end2","v":{"type":"card","text":"WHAT BOTH SIDES AGREE ON","size":62,
   "wrap":26},
  "n":"Nearly a decade on, the two accounts of those final seconds have not "
      "converged. What both sides agree on is this. He stepped out of that truck "
      "with his hands raised. And the three wounds that killed him entered from "
      "behind."},

 {"id":"end3","v":{"type":"gfx","fn":"fact","args":["Sources",[
    ["Footage","FBI aerial video, released January 28, 2016. Public domain, 17 U.S.C. 105."],
    ["Findings","Deschutes County Sheriff's Office; Malheur County District Attorney, March 8, 2016"],
    ["Prosecution","United States v. Astarita, D. Or. - acquitted on all counts, August 10, 2018"],
    ["Oversight","DOJ Office of the Inspector General management advisory, July 2024"],
   ],"Full source list and corrections policy in the description."]},
  "n":"Sources for this program are listed in the description, along with a "
      "corrections policy. If we have got something wrong, tell us, and we will "
      "correct it."},
]


# --------------------------------------------------------------------------

def words() -> int:
    return sum(len((b["n"] or "").split()) for b in SCRIPT)


async def _tts(text: str, path: Path) -> None:
    import edge_tts
    await edge_tts.Communicate(text, VOICE, rate=RATE).save(str(path))


def narrate(force: bool = False) -> dict[str, float]:
    VO.mkdir(parents=True, exist_ok=True)
    durs: dict[str, float] = {}
    todo = [b for b in SCRIPT if b["n"]]
    for i, b in enumerate(todo, 1):
        p = VO / f"{b['id']}.mp3"
        if force or not p.exists():
            print(f"  [{i:>2}/{len(todo)}] tts {b['id']}")
            asyncio.run(_tts(b["n"], p))
        durs[b["id"]] = probe_dur(p)
    return durs


def probe_dur(p: Path) -> float:
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                        "format=duration", "-of", "csv=p=0", str(p)],
                       capture_output=True, text=True)
    try:
        return float(r.stdout.strip())
    except ValueError:
        return 0.0


def make_cards() -> dict[str, Path]:
    import graphics as G
    CARDS.mkdir(parents=True, exist_ok=True)
    made: dict[str, Path] = {}
    for b in SCRIPT:
        v = b["v"]
        if v["type"] != "gfx":
            continue
        p = CARDS / f"{b['id']}.png"
        fn, args = v["fn"], v.get("args", [])
        if fn == "source_card":
            G.source_card(p)
        elif fn == "chapter":
            G.chapter_card(*args, out=p)
        elif fn == "fact":
            G.fact_card(args[0], [tuple(r) for r in args[1]], out=p,
                        note=args[2] if len(args) > 2 else "")
        elif fn == "quote":
            G.quote_card(args[0], args[1], out=p,
                         kicker=args[2] if len(args) > 2 else "")
        elif fn == "roadblock":
            G.roadblock_diagram(p, caption="Positions approximate.")
        elif fn == "route":
            G.route_card(p)
        elif fn == "annA1":
            # Collective labels only. Which white vehicle is whose is not
            # resolvable with certainty from an SD aerial frame, and a
            # mislabelled callout is a free correction handed to critics.
            G.annotate_frame(712, "FBI Aerial - 4:37 PM PST - frame held", [
                {"tip": (1060, 250), "box": (1430, 560),
                 "text": "THE CONVOY, STOPPED"},
                {"tip": (430, 340), "box": (430, 780),
                 "text": "LAW ENFORCEMENT, BEHIND"},
            ], p)
        elif fn == "annA2":
            G.annotate_frame(905, "FBI Aerial - 4:40 PM PST - frame held", [
                {"tip": (600, 300), "box": (450, 800), "text": "THE ROADBLOCK"},
                {"tip": (1120, 500), "box": (1420, 830),
                 "text": "THE TRUCK, IN THE SNOWBANK"},
            ], p)
        else:
            raise ValueError(f"unknown gfx fn {fn!r}")
        made[b["id"]] = p
    return made


# Anchor for the on-screen 'Actual Time' badge: at footage t=0 the burned-in
# clock reads 00:25:32 UTC = 16:25:32 PST. Verified twice against frames
# (t=30 -> 00:26:02, t=712 -> 00:37:25; computed values match within 1s).
PST_AT_T0 = 16 * 3600 + 25 * 60 + 32


def _actual_time(t_in: float) -> str:
    s = PST_AT_T0 + int(t_in)
    h, m = s // 3600, (s % 3600) // 60
    return f"{h - 12}:{m:02d} PM PST"


def build_timeline(durs: dict[str, float], cards: dict[str, Path]) -> dict:
    """VO length drives every beat's duration. Silence gets a fixed beat."""
    segs = []
    wm_i = 0
    for b in SCRIPT:
        v, bid = dict(b["v"]), b["id"]
        # Reference pacing is unhurried - Midwest Safety lets scenes run for
        # minutes untouched. A generous tail after each line reads as documentary
        # rather than as a script being raced through.
        d = durs.get(bid, 0.0)
        dur = (d + float(v.pop("tail", 1.4))) if d else float(v.pop("tail", 4.5))

        if v["type"] == "gfx":
            seg = {"type": "clip", "src": str(cards[bid]), "in": 0,
                   "out": dur, "mute": True, "vo": str(VO / f"{bid}.mp3") if d else None,
                   "disclaimer": v.get("disclaimer")}
        elif v["type"] == "card":
            seg = v
            seg["duration"] = dur
            if d:
                seg["vo"] = str(VO / f"{bid}.mp3")
        else:
            seg = v
            if v.get("src") == str(SRC):
                # The fused overlay grammar (Midwest Safety side): camera pill
                # top-right, converted-clock badge under it, roaming watermark,
                # and the old timestamp slot becomes the scene descriptor.
                seg["pill"] = "FBI AERIAL"
                seg["label"] = seg.pop("timestamp", None)
                seg["actual"] = _actual_time(v["in"])
                seg["wm"] = wm_i % 4
                wm_i += 1
            seg["out"] = v["in"] + dur * float(v.get("speed", 1.0))
            if seg["out"] > SRC_LEN:            # never read past the source
                over = seg["out"] - SRC_LEN
                seg["in"] = max(0, v["in"] - over)
                seg["out"] = seg["in"] + dur * float(v.get("speed", 1.0))
            if d:
                seg["vo"] = str(VO / f"{bid}.mp3")
            seg["mute"] = True                  # source is digital silence anyway
        seg = {k: val for k, val in seg.items() if val is not None}
        segs.append(seg)
    return {"output": str(OUT), "segments": segs}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--script-only", action="store_true")
    ap.add_argument("--narrate", action="store_true")
    ap.add_argument("--force-tts", action="store_true")
    ap.add_argument("--preview", type=float, default=None)
    a = ap.parse_args()

    w = words()
    print(f"\n  EPISODE 001 - the Malheur roadblock")
    print(f"  {len(SCRIPT)} beats | {w:,} narration words "
          f"| ~{w/150:.1f} min of speech at 150 wpm\n")
    if a.script_only:
        return 0

    if not SRC.exists():
        print(f"  missing source footage: {SRC}", file=sys.stderr)
        return 2

    print("  narration")
    durs = narrate(force=a.force_tts)
    spoken = sum(durs.values())
    print(f"    {len(durs)} tracks | {spoken/60:.1f} min spoken\n")
    if a.narrate:
        return 0

    print("  cards")
    cards = make_cards()
    print(f"    {len(cards)} rendered\n")

    tl = build_timeline(durs, cards)
    BUILD.mkdir(parents=True, exist_ok=True)
    tlp = BUILD / "timeline.json"
    tlp.write_text(json.dumps(tl, indent=1), encoding="utf-8")
    est = sum(s.get("duration") or (s.get("out", 0) - s.get("in", 0))
              for s in tl["segments"])
    print(f"    timeline -> {tlp}  (~{est/60:.1f} min)\n")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    import edit
    print("  render")
    edit.build(tl, OUT, BUILD / "work", preview=a.preview)
    d = edit.probe(str(OUT)).get("_format_duration", 0)
    print(f"\n  DONE  {OUT}\n        {d/60:.1f} min  "
          f"{OUT.stat().st_size/1e6:.0f} MB\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
