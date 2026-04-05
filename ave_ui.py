import urllib.request
import urllib.parse
import json
import math
import calendar
from datetime import datetime, timedelta, date
import streamlit as st

# ==========================================
# PAGE CONFIGURATION
# ==========================================
st.set_page_config(page_title="Aristo Voyages Engine - AVE", layout="wide", page_icon="🌌")

# ==========================================
# 1. CORE DATA DICTIONARIES (MASSIVELY EXPANDED)
# ==========================================
CHALDEAN = {'A':1,'B':2,'C':3,'D':4,'E':5,'F':8,'G':3,'H':5,'I':1,'J':1,'K':2,'L':3,'M':4,'N':5,'O':7,'P':8,'Q':1,'R':2,'S':3,'T':4,'U':6,'V':6,'W':6,'X':5,'Y':1,'Z':7}
VOWELS = ['A','E','I','O','U']

COMPAT = {
    1:{'f':[1,2,3,5,6,9], 'e':[8]}, 2:{'f':[1,2,3,5], 'e':[4,8,9]}, 3:{'f':[1,2,3,5], 'e':[6]},
    4:{'f':[1,5,6,7], 'e':[2,4,8,9]}, 5:{'f':[1,2,3,5,6], 'e':[]}, 6:{'f':[1,5,6,7], 'e':[3]},
    7:{'f':[1,3,4,5,6], 'e':[]}, 8:{'f':[3,5,6,7], 'e':[1,2,4,8]}, 9:{'f':[1,3,5], 'e':[2,4]}
}

NATURE_MAP = {
    1: {
        "l": "Sun", "c": "Authoritative & Sovereign", 
        "element": "Water (Lo-Shu) / Fire (Vedic)", "dir": "North", "family": "Middle Son",
        "d": "As the King of the planetary cabinet, you are an innate leader driven by a desire to command. You possess immense willpower, independence, and an entrepreneurial spirit. You prioritize logic, ego, and high visibility.",
        "pos": "Core, Authority, Confidence, Government, Leadership.",
        "neg": "Impulsiveness, Greedy, Destructive, Self-Centred, Arrogant, Over authority.",
        "char": "Leadership quality, authorities, innovators, dominating, royal. Always want to lead - 'freedoms band kar reh nahin sakte (aur dabb kar bhi nahin reh sakte)'.",
        "root": "Over-identification with ego and the profound fear of being subordinated, ignored, or losing control. This leads to dictatorial behavior and rejecting valuable advice.", 
        "res": "Can build immense empires and structures, but risks profound isolation, alienation of loved ones, and severe stress-induced health issues if empathy and delegation are not actively cultivated.", 
        "career": "Government, Administration, CEO, Politics, Medicine, Department Head."
    },
    2: {
        "l": "Moon", "c": "Nurturing & Receptive", 
        "element": "Earth (Lo-Shu) / Water (Vedic)", "dir": "South-West", "family": "Mother / Older Woman",
        "d": "Representing the Queen, you are highly sensitive, cooperative, and deeply connected to others' emotions. You process life primarily through feelings and intuition, making you a natural peacemaker.",
        "pos": "Emotion, Subconscious, Diplomatic, Caring, Mediator.",
        "neg": "Emotional Imbalance, Impatience, Anxious, Egocentric, Dismissive.",
        "char": "Vacillating mind, very good in helping others, best intuition. Avoid crowds. 'Jaldi se logo se mix up nahin hote but jab dil mein basa lete hai toh no exit'. Pal mein tola pal mein masha.",
        "root": "Extreme emotional permeability; absorbing others' trauma as your own, fearing confrontation, and seeking constant external validation to feel secure.", 
        "res": "Master of diplomacy and healing, but highly prone to lifelong indecision, toxic emotional dependency, and severe depressive mood swings if strict emotional boundaries are not established.", 
        "career": "Healing, Nursing, Psychology, Arts, Liquids, Teaching, HR."
    },
    3: {
        "l": "Jupiter", "c": "Expansive & Philosophical", 
        "element": "Wood", "dir": "East", "family": "Eldest Son",
        "d": "Governed by the Guru, you are driven by the pursuit of wisdom, moral growth, and creative expression. You are naturally optimistic, expansive, and possess a strong sense of universal justice.",
        "pos": "Teacher, Expert, Insights, Expansion, Judicious, Optimistic, Farsighted, Wisdom.",
        "neg": "Irresponsibility, Indulgent, Unrealistic, Confrontational, Over Optimistic.",
        "char": "Always hungry for knowledge, very good counsellor. 'Jahan na pahuche ravi vahan pahuche kavi'. Mind visualisation is best. Good starter but bad finisher. Best teacher/preacher.",
        "root": "A rigid adherence to personal dogmas, a subconscious overestimation of one's own wisdom, and an intense, combative dislike for being corrected or taught by others.", 
        "res": "Attains high societal respect, wealth, and educational success, provided arrogance, 'preachiness', and physical overindulgence (weight gain) are kept strictly in check.", 
        "career": "Education, Law, Consulting, Finance, Occult, Writing, Advisory."
    },
    4: {
        "l": "Rahu", "c": "Unconventional & Disruptive", 
        "element": "Wood", "dir": "South-East", "family": "Eldest Daughter",
        "d": "Ruled by the North Node, you are the master builder who thrives in chaos. You combine relentless, structural hard work with sudden, life-altering ideas. You achieve your goals through unorthodox methods.",
        "pos": "Leader, Attention, Headiness, Innovative, Idealistic, Protective, Revolutionary.",
        "neg": "Destructive, Radical, Disruptive, Egocentric, Overconfident, Unrealistic.",
        "char": "Always in controversy, success milege but with hurdles. Dabang, rebellious, they always want to dictate. Short tempered, abusive, 'bina logic k aage nahin chal sakte', chupa rustam.",
        "root": "A chaotic inner rebellion against traditional structures, an obsession with the material illusion (Maya), and a tendency to attract sudden systemic disruptions to your life.", 
        "res": "Achieves massive material success through relentless hard work, usually following severe early-life instability. Must strictly avoid shortcuts, gambling, and deceit, which will trigger catastrophic downfalls.", 
        "career": "Tech, Photography, Aviation, Mass Media, Engineering, Logistics."
    },
    5: {
        "l": "Mercury", "c": "Dynamic & Analytical", 
        "element": "Earth", "dir": "Center", "family": "Self / All Children",
        "d": "Ruled by the Prince, you are a sharp, witty communicator and a master of logic. You thrive in fast-paced environments requiring rapid thinking, networking, and high adaptability.",
        "pos": "Mind, Duality, Conscious mind, Quick, Logical, Intelligent, Discriminative, Proper.",
        "neg": "Thoughtlessness, Insist, Hesitant, Over confidence, Suspicious, logical over-drive.",
        "char": "Luckiest number. Born lucky. Most adjustable nature, 'koi gila shikva nahin life se'. Balanced, bounce back in life, intelligent, entertaining, sensitive, lazy, aalsi, befikr.",
        "root": "Nervous restlessness, an inability to commit to long-term structures, and a deep-seated fear of losing personal freedom or being 'bored', leading to abandoned projects.", 
        "res": "Achieves incredible networking and business success; masters the art of mass communication. However, must guard against nervous system burnout, erratic career hopping, and superficiality.", 
        "career": "Business, Sales, Marketing, Communications, Travel, Trading."
    },
    6: {
        "l": "Venus", "c": "Harmonious & Aesthetic", 
        "element": "Metal", "dir": "North-West", "family": "Father / Patriarch",
        "d": "Ruled by the planet of beauty and love, you are magnetically drawn to luxury, aesthetics, and comfort. You place immense value on family bonds and naturally attract wealth.",
        "pos": "Artist, Designer, Discrimination, Devoted, Beautiful, Luxury, Brand, Joyful, Passionate.",
        "neg": "Innocence, Impulsive, Flirtatious, Possessiveness, Excessive Lust, Jealous.",
        "char": "Truly family people. Opposite sex attraction. Highly manipulative, jugadu, highly romantic. 'Soch samaj kar hi answer deta hai'. Sensual, shrewd, guru ghantaal, love traveling.",
        "root": "Equating personal worth with material luxury and relying entirely on external validations of love. Prone to intense jealousy, possessiveness, or smothering loved ones.", 
        "res": "A life surrounded by comfort, wealth, and powerful family bonds. Requires extreme discipline against overindulgence, vanity, and financial waste on pure aesthetics.", 
        "career": "Glamour, Design, Hospitality, Arts, Luxury Goods, Entertainment."
    },
    7: {
        "l": "Ketu", "c": "Analytical & Ascetic", 
        "element": "Metal", "dir": "West", "family": "Youngest Daughter",
        "d": "Ruled by the South Node, you are a deep researcher of the unseen. You possess a brilliant, analytical mind coupled with profound spiritual intuition. You naturally detach from the material.",
        "pos": "Mystic, Community, Intention, Optimistic, Profound, Unshakeable, Responsible, Spiritual.",
        "neg": "Over Idealistic, Unrealistic, Self-Sacrifice, Fanatic, Mistaken, Imprudent, Forceful.",
        "char": "Trust jaldi kar lete hai, life mein hamesha dhookha hi milta hai. Low in confidence, highly spiritual/religious, occult, highly secretive, confused, self-doubt, searcher/researcher.",
        "root": "Existential dissatisfaction with the material world, chronic internal confusion, and a persistent, agonizing feeling of being fundamentally misunderstood by peers.", 
        "res": "Generates profound spiritual, analytical, and investigative breakthroughs. Often requires significant periods of necessary isolation. Must actively fight the urge to completely disconnect from reality.", 
        "career": "Research, Occult, Analysis, Coding, Spiritual Guidance, Data Science."
    },
    8: {
        "l": "Saturn", "c": "Disciplined & Karmic", 
        "element": "Earth", "dir": "North-East", "family": "Youngest Son",
        "d": "Ruled by the Karmic Judge, you are the architect of material reality. Your success comes exclusively through long-term planning, extreme discipline, and overcoming recurring delays.",
        "pos": "Stillness, Focus, Strength, Careful, Reliable, Punctual, Responsible, Realistic, Stability.",
        "neg": "Laziness, Ineffective, Defensive, Dominating, Uncompromising, Insensitive, Restrictive.",
        "char": "Struggle whole life, success delayed but not denied. Personality just like bulldozers, 'aade teh vaade'. Fixed ideas. 'Jo keh diya woh keh diya'. Best money managers, want isolation.",
        "root": "Deep-seated fear of lack, poverty, and failure, driving a relentless, joyless pursuit of material security. A tendency to view life as pure suffering and labor.", 
        "res": "Yields unshakable, generational wealth and absolute authority achieved in the latter half of life through sheer endurance. Must avoid becoming overly cynical, bitter, or emotionally cold.", 
        "career": "Law, Real Estate, Heavy Industry, Labor Management, Construction."
    },
    9: {
        "l": "Mars", "c": "Courageous & Kinetic", 
        "element": "Fire", "dir": "South", "family": "Middle Daughter",
        "d": "Ruled by the Commander, you are a fierce protector and warrior. You are driven by passionate execution, immense physical vitality, and a deep humanitarian instinct to shield the weak.",
        "pos": "Force, Action, Desire, Courage, Spontaneous, Enthusiastic, Humanitarian.",
        "neg": "Aggressiveness, Rigid, Erratic, Dominating, Desperate, Defensive, Reckless, Rebellious.",
        "char": "Personality just like 'Daanveer Karna'. 'Mood is good toh jaan bhi maang lo'. Always ready to help. Kabhi help ko mana nahin karte. In return vapis kuch nahin mangate.",
        "root": "Impulsive, unchanneled anger, a reactive need to dominate conflicts to feel secure, and an absolute inability to tolerate perceived disrespect or subordination.", 
        "res": "Produces heroic achievements and the ability to champion the weak. Will achieve massive fast-paced success provided impulsivity, explosive rage, and physical recklessness are tightly restrained.", 
        "career": "Military, Police, Sports, Surgery, Engineering, Firefighting."
    }
}

PLANES_DATA = {
    "6,7,2": {
        "n": "Karma Plane (Actions / Execution)",
        "full": "Emotionally mature, deeply caring, responsible and spiritually inclined. Great at relationships and family duties. Action takers, quick decision makers, good for outdoor sports. You grab opportunities effortlessly.",
        "miss_1": {
            2: "Responsible and introspective, but struggles to express feelings. May seem cold or detached in relationships, but attracts the opposite sex easily. Often falls in love quickly.",
            6: "Deeply emotional and intuitive, spiritually rich, but may avoid practical responsibility. Often escapes duties. Money is not a priority; naturally gifted in occult and healing.",
            7: "Emotionally giving and responsible, but lacks inner calm. May fear being alone or avoid self-reflection. Good looking physically; family attachments become hurdles in personal growth."
        },
        "only_1": {
            6: "Dutiful but lacks emotional depth and spiritual connection. May carry massive burdens alone and struggles to bond deeply with others.",
            7: "Detached, lone thinker. Lacks emotional warmth and social responsibility. Always fears taking action, and feels constant disappointment after executing tasks. Needs constant support.",
            2: "Emotionally reactive, bases actions purely on emotion. Over-dependent on others, lacks structured responsibility. Constantly seeks validation."
        },
        "empty": "Emotionally blocked, avoids responsibility, and poor in relationships. Suffers from isolation and guilt. Delays taking actions, thinks multiple times, misses opportunities, and is prone to laziness."
    },
    "1,5,9": {
        "n": "Aggressive Plane (Will Power / Determination)",
        "full": "Strong determination, ultimate leadership ability, mentally stable and resilient. Can overcome any difficulty with clear decisions. Immense willpower; the true mark of a dominative personality with a fight-back attitude.",
        "miss_1": {
            9: "Good presence and adaptability, but lacks the initial fiery spark. You have intellect and ego, but lack physical courage to initiate the battle. You over-analyze and fail to strike.",
            5: "Can see the bigger picture and adapt, but lacks self-drive. Kind-hearted but manipulates to get work done. Strong communication, but often needs an external push.",
            1: "Clear about goals but emotionally unbalanced. Commanding nature and leadership qualities, but lacks the sovereign ego to sustain willpower when heavily criticized or opposed."
        },
        "only_1": {
            1: "Self-driven but poor focus and unstable mind. Starts strong but highly inconsistent. Show of power is purely by words. Cannot get situations under control; imbalanced willpower.",
            5: "Emotionally stable but completely directionless. Lacks identity and aggressive vision. Passive, handles situations by smartness and communication rather than brute force.",
            9: "Big dreams, no action. Gets easily distracted. Lacks courage to pursue structured goals. Pure aggression and force that is highly impractical. 'Keeps roaring without any reason like morning chirping of birds'."
        },
        "empty": "Mentally weak, highly dependent, easily influenced. Cannot decide or lead. Feels completely lost under pressure, loses hope at every point, non-motivated, and suffers frequent failures."
    },
    "8,3,4": {
        "n": "Vision Plane (Thought / Mission)",
        "full": "Practical, creative, hardworking. Builds life with skill, focus, and balance. A 'builder' in the true sense of career and systems. Strong thinking power, visionary, goal-oriented, and master of strategy.",
        "miss_1": {
            4: "Visionary and hardworking but lacks structure. Grand ideas and discipline, but struggles to organize the first step. Good for real estate, arts, and technical arguments.",
            8: "Good planner and creative thinker but lacks work discipline. May delay execution. Intelligent and straightforward, but abandons strategies mid-way. Fails to finish projects.",
            3: "Strong executor and doer but lacks the creative spark. Tends to follow others' ideas. Small friend circle, makes enemies easily. Success is heavily delayed but not denied; own efforts change life 360 degrees."
        },
        "only_1": {
            8: "Works hard but lacks planning and creative vision. Easily overworked or misused. Always tries to judge others and talks of justice, but takes a baseless approach.",
            4: "Rigid, methodical, but lacks imagination and energy. Stays stuck in routine life. Purely mind-game thoughts with no expansive growth.",
            3: "Great ideas, no discipline or hard work. Lives in dreams and avoids practical responsibilities. Only aggressive, ungrounded thoughts."
        },
        "empty": "Unstable mindset, avoids structure and effort. Lacks life direction and work ethic. Loss of vision, multiple uncompleted approaches, highly unclear thoughts."
    },
    "6,1,8": {
        "n": "Applied Plane (Practical / Reality)",
        "full": "Ambitious, goal-driven, responsible, confident, and hardworking. Capable of big achievements and karmic rewards. Very practical nature, believes in materialist gains. Open personality, excels in jobs and relationships.",
        "miss_1": {
            8: "Confident and responsible but avoids real, grinding effort. Talks big but under-delivers. Not good for married life. Luxury comes easily; highly focused on looking rich in presentation.",
            6: "Hardworking and self-confident but avoids emotional responsibilities. Image-conscious, aggressive nature. Prone to authorities, insults, litigations, and allegations. Loves varied careers.",
            1: "Practical and loyal but lacks self-belief. Works hard for others without recognition. Money comes when needed. Always faces health issues (personal problems). Needs regular exercise."
        },
        "only_1": {
            6: "Dutiful but lacks confidence and grinding energy. Feels burdened or underappreciated. Highly image-conscious but lacks authority to lead.",
            1: "Self-belief is high but lacks discipline and consistency. Lives in ego or illusion without the grit to manifest reality.",
            8: "Hardworking but lacks purpose and direction. Feels efforts go unrewarded. Not good for married life or partnerships. Life becomes joyless drudgery."
        },
        "empty": "Struggles in worldly success, low ambition, avoids effort, lacks drive and recognition. Often has severe karmic setbacks. Hard to get a luxury life, loses practical temperament, extreme delays in achieving goals."
    },
    "7,5,3": {
        "n": "Attachment Plane (Emotional / Caring)",
        "full": "Emotionally balanced, expressive, intuitive, creative, and caring. Excellent in relationships, sensitive yet stable. Attains deep satisfaction in life. Artistic, good learner, golden heart.",
        "miss_1": {
            3: "Emotionally deep and intuitive, but lacks a creative outlet. Feels emotions but cannot express them well. Attractive personality, highly business-oriented, good communicator.",
            7: "Expressive and emotionally aware, but lacks inner grounding. Seeks too much external validation. Lucky in money matters, highly relational behavior, good for education businesses.",
            5: "Deep thinker, intuitive and artistic, but emotionally detached or cold. Struggles to express feelings. Lucky person, highly skilled, excellent potential in occult sciences."
        },
        "only_1": {
            7: "Introspective, wise, but emotionally distant. Appears cold or unreachable. Intuitive researcher who does not believe people easily.",
            5: "Emotionally reactive, moody, easily hurt. Lacks deep understanding. Desires multiple experiences in life and enjoys life to the fullest. Very balanced in difficult situations.",
            3: "Highly expressive or artistic but emotionally unstable. Prone to relationship drama. Knowledgeable, lazy, quick learner, entirely focused on learning."
        },
        "empty": "Emotionally blocked, detached, poor in relationships. Suppresses feelings or feels entirely empty inside. Emotionally imbalanced, unable to focus on tasks. A 'successful failure'."
    },
    "2,9,4": {
        "n": "Psychology Plane (Mental / Mind)",
        "full": "Logical, intuitive, mentally sharp. Uses both head and heart effortlessly. Highly intellectual and strategic. Uses the mind perfectly while making decisions. Genius at mind games, 100% mentally active.",
        "miss_1": {
            4: "Imaginative and caring, but lacks unconventional logic. Makes emotional decisions and avoids hard facts. Struggles with health; legal matters may suddenly appear.",
            2: "Smart and visionary, but emotionally distant. Faces harsh issues in relationships. Has a helping nature, but strategy is overly harsh. Spiritual but misleads people easily.",
            9: "Good executor, emotionally aware, but lacks bigger aggressive vision. Faces confusion in big decisions. Prone to bad company, misbehaviors, and severe family problems from elders or siblings."
        },
        "only_1": {
            2: "Over-sensitive and lacks logic and vision. Feels mentally weak or confused. Caring nature, simple person, deeply family-oriented.",
            4: "Rigid thinker, highly logical but lacks flexibility and emotion. Misses opportunities due to over-practicality. Hardworking but faces extreme struggle. Does not like manipulative people.",
            9: "Dreamer, spiritual, but poor execution. Lives in illusions or lacks grounding. Artistic, short-tempered, thinks purely from the heart, desires to work for society but lacks the logic to do so."
        },
        "empty": "Unclear thinking, scattered focus, severe difficulty making decisions. Emotionally reactive and completely unable to utilize inherent strengths in the right ways."
    },
    "6,5,4": {
        "n": "Planning Plane (Golden / Raj Yog / Input)",
        "full": "Highly responsible, organized, emotionally stable, dependable. Manages home and work with supreme balance. This diagonal connects mind, body, and spirit perfectly. A natural magnet for prosperity.",
        "miss_1": {
            4: "Caring and responsible, but completely poor in planning. Acts based on feelings, not logic. Wealth is easily lost to poor organization and chaos.",
            6: "Hardworking and adaptable, but avoids aesthetic/emotional responsibility. Procrastinates or leaves tasks unfinished. Cannot network or adapt, causing empires to stagnate.",
            5: "Responsible and disciplined, but emotionally cold. Seems rigid or controlling. Works hard and plans well, but life lacks true comfort, luxury, and family bliss."
        },
        "only_1": {
            6: "Dutiful but cold and inflexible. Feels emotionally drained or lonely without the structure to support their desires.",
            5: "Emotional but completely ungrounded and disorganized. Desperately needs external help to handle real-world tasks.",
            4: "Highly organized but lacks warmth, empathy, and adaptability. Becomes highly mechanical or too rigid."
        },
        "empty": "Irresponsible, severely disorganized, and emotionally unstable. The flow of success is constantly broken by lack of structural input."
    },
    "8,5,2": {
        "n": "Results Plane (Silver / Raj Yog / Output)",
        "full": "Emotionally mature, caring, cooperative, balanced in relationships. Reliable in social and family roles. Good listener and peacemaker. The ultimate indicator for massive real estate success and building generational wealth.",
        "miss_1": {
            2: "Grounded and practical but emotionally blunt. Lacks sensitivity, resulting in strained communication. You have business sense, but lack empathy to understand business partners.",
            8: "Emotionally expressive, cooperative, but lacks a sense of duty. Avoids responsibilities in relationships. Lacks the gritty endurance required to actually build what you conceptualize.",
            5: "Caring and dutiful but emotionally introverted. Struggles to express feelings or adapt. You have intuition and hard work, but cannot efficiently scale operations or communicate your value."
        },
        "only_1": {
            8: "Dutiful but emotionally dry. Suppresses feelings and remains emotionally distant in all relationships.",
            5: "Emotionally reactive, moody. Lacks empathy and social depth. Struggles intensely with carrying out structured responsibility.",
            2: "Over-emotional, overly dependent on others. Struggles intensely with stability and collapses under criticism."
        },
        "empty": "Detached, lacks empathy, emotionally imbalanced, socially disconnected. Finds it nearly impossible to build or maintain lasting relationships or property."
    }
}

SMALL_ROWS_DATA = {
    "1,7": {"n": "Action & Disconnect", "d": "Go into Deep Research. Creates a severe push-pull dynamic. Causes sudden shifts in life paths and frequent, aggressive friction in close relationships."},
    "7,9": {"n": "Vairagya & Intuition", "d": "Keep Balancing Difficult Situation. Promotes intense spiritual detachment (Vairagya). Grants incredibly sharp intuitive instincts."},
    "3,9": {"n": "Litigation & Argumentation", "d": "Litigation, Argumentation. Creates a fiery, aggressive pursuit of knowledge, but leads to constant debates and legal friction."},
    "3,1": {"n": "Spiritual & Intelligent", "d": "Spiritual, Knowledge, Intelligent. A regal combination. You lead by immense wisdom and moral authority."}
}

MISSING_TRAITS = {
    1: "Difficulty in expressing inner views; always needs support from others, egoless. May stammer at an early age. Spends most of their time helping others but gets overshadowed.",
    2: "Lack of sensitivity and intuition. May ignore others' feelings, refuse to admit mistakes, and constantly justify wrong actions. Impatient and unpunctual.",
    3: "Lacks creativity and imagination. Tends to underestimate own abilities and surrenders easily to difficult situations. Lacks logical thinking when distracted.",
    4: "Lack of discipline and organization. Clumsy execution, low self-motivation, and intense struggle with set routines.",
    5: "Lack of balance in every sphere of life. Lacks the driving versatility to achieve goals. Fails at multi-tasking and requires constant external motivation.",
    6: "Poor bonding with home and family. Weak relationship sector. May face severe marriage problems and does not get societal support in crunches.",
    7: "Lack of spiritualism, religion, or deep reflection. Can be highly inconsiderate, disorganized, and hates being left alone.",
    8: "Poor in financial management. Highly spendthrift, impulsive, and careless. A blindly trusting nature often causes severe financial harm.",
    9: "Overlooks the feelings of others. Can be overly detached, oblivious, and lacks the humanitarian energy to care for community needs."
}

REPETITIVE_TRAITS = {
    1: {1: "May Be Good Communicator but Find It Hard to Allow Their Inner Self to Emerge. Introvert, practical.", 2: "Excellent Communication / Articulate / Impartial.", 3: "Chatter Box or Introvert Depending Upon Situation. Talkative.", 4: "Expressive / Misunderstood in The Society. May Be Good Communicator/ Scandals/ Controversy but Definitely Big Name and Fame in The Society."},
    2: {1: "Sensitive And Good Intuition but May Not Use It.", 2: "Highly Intelligent, Sensitive and Intuitive. Easily Hurt.", 3: "Over Sensitive, Easily Hurt and Avoid Big Gatherings.", 4: "Impatient And Extremely Sensitive. May Face Depression in The Life."},
    3: {1: "Good And Creative Brain. Practical.", 2: "Good Imagination / Good Communication. May Be Eccentric and Enjoy Flouting Conventional Rules.", 3: "Over Imagination and May Not Connect Well with The Society. Dreamers.", 4: "Impractical And Fearful and Lives in A Fool's Paradise."},
    4: {1: "Practical And Hard Working, Enjoy Hands on Activities.", 2: "Excellent Organizational Skills, Create Order Out of Chaos, Materialistic and Disciplined. Sometimes Penny-Wise Pound Foolish.", 3: "Struggle And Can Not Identify Their True Potential and Waste Their Time in Wrong Field.", 4: "Completely into physical activity. Struggle And Can Not Identify Their True Potential and Waste Their Time in Wrong Field."},
    5: {1: "Emotionally Well Balanced, Self-Accountable and Self-Responsible, Lazy.", 2: "Highly Romantic, Always Young at Heart / Intense, Determined. Lazy And Always Motivate and Inspire Others.", 3: "Boundless energy. Always Keep Their Resignation in The Pocket. Can't Tolerate Interference in Their Life.", 4: "Prompt action. Exaggerate The Things. Speak Unwittingly Over Adventurous and Prone to Accidents."},
    6: {1: "Having Great Love for Their Home and Loved Ones and Centre of Attraction In The Family.", 2: "Worried About and Obsessed with Their Kids and Loved Ones. Sense Of Insecurity.", 3: "Always Look at The Negative Side of Life and Become Hinderance in The Progress of Their Kids.", 4: "Weak Emotionally Across Relationship."},
    7: {1: "One Time 7: Disappointment in Love, Health, Money and Emotional Setbacks.", 2: "Highly Disappointed in The Area of Love Health and Money And Frequently Deceived By Their Own. Spiritualism And Occult. Can Solve Intricate.", 3: "Marriage May Be a Problem, Broken Hearts In Love, Attracted Towards Spiritualism, Religion And Occult.", 4: "Depression Because Relationship Sector Is a Problem. Marriage And Love Issues."},
    8: {1: "One Time 8: Ability to Manage Their Money and Finance, Logical and Argumentative.", 2: "Do Not Trust Others, Always Rely on Their Own Experience. Keep Money in Multiple Pockets and Multiple Bank Accounts.", 3: "Struggle, Stubborn, Rigid and Fixed Ideas.", 4: "Extremely Restless and Have a Strong Need for Change."},
    9: {1: "Intelligent And Humanitarian. Ambitious.", 2: "Intelligent And Think That They Are the Best, Try to Prove Their Point.", 3: "Intelligent And Tend to Criticize Others. Need To Channelize Their Intelligence, May Not Find Reciprocation in The Love.", 4: "Caught In a Channel, Highly Egoistic, Unpredictable Somersault. Think That They Are the Best and Does Not Connect Well in Their Day-To-Day Life With Society."}
}

PY_DETAILS = {
    1: "Launch new projects, ventures, or paths. Reinvent yourself - new job, location, relationship, or mindset. Step into leadership roles or take more control of your direction. Develop courage and confidence. Trust your intuition and take initiative. Learn self-reliance without isolating yourself. Say 'yes' to new opportunities. Take calculated risks. AVOID: Impulsiveness, ego conflicts, loneliness, overworking.",
    2: "Embrace vulnerability as strength. Nurture partnerships and teamwork. Focus on self-care and emotional grounding. Be gentle with yourself and others. A slow and gentle year where you must patiently wait. AVOID: Feeling stuck or dependent on others. Over-sensitivity or indecisiveness.",
    3: "Creative pursuits, art, writing, music, performance, social media. Building a strong social network. Travel and exploration. Express your truth authentically. Learn to balance fun with responsibility. Cultivate optimism. Stay organized despite the busy social pace. Say what you mean, mean what you say. Follow what brings genuine joy. AVOID: Scattered energy, superficiality, procrastination, drama in relationships if emotions aren't expressed clearly.",
    4: "Build long-term stability (career, home, finances, health). Create routines and systems that last. Strengthen personal integrity. Embrace delayed gratification. Learn the value of steady progress. Get organized. Break big goals into practical steps. Keep a balanced work-life schedule. Celebrate small wins. AVOID: Feeling stuck, tired, or overburdened. Rigid thinking.",
    5: "Travel, new experiences, meeting new people. Breaking free from limitations. Innovation and exploration of passions. Embrace uncertainty as opportunity. Adapt quickly without losing focus. Trust your instincts. Stay flexible but grounded. Say yes to adventure but keep your priorities clear. Focus on personal freedom with responsibility. AVOID: Chaos, inconsistency, impulsiveness. Commitment issues.",
    6: "Strengthening family bonds, romantic partnerships. Building or improving your home life. Community involvement. Learn to say no and avoid overextending. Balance duty and self-care. Practice compassion with healthy boundaries. Make love and harmony a priority. Address responsibilities without losing yourself. Create beauty and comfort in your environment. AVOID: Over-giving, feeling trapped in obligations. Family or relationship tensions.",
    7: "Formal and informal education, meditation, wisdom, spirituality, research. Sabbatical (Rest/Relax). Keep a journal, explore inner work. Don't force external results - they'll come later. Learn something deeply. AVOID: Isolation, overanalysing, emotional withdrawal. Feeling 'on pause' in outer life.",
    8: "Career breakthroughs, financial gains, leadership roles. Manifesting long-term goals. Stepping into your personal power. Balance power with integrity. Manage money and authority wisely. Stand tall in your abilities. Think strategically, act confidently. Be ethical and clear in negotiations. Prioritize your well-being amidst ambition. Workaholic period. AVOID: Burnout, control struggles, work-life imbalance. High pressure.",
    9: "Healing old wounds, finishing unfinished business. Letting go of jobs, relationships, or habits that have run their course. Expanding compassion and wisdom. Trust the process of release. Embrace change with grace. Make peace with the past. Don't cling; flow with transitions. Forgive and close chapters with love. Prepare for a new cycle ahead. TRAP PERIOD - do not initiate massive new changes. AVOID: Emotional intensity, nostalgia, resistance to change. Feeling uncertain about the future."
}

MASTER_KARMIC_PY = {
    11: "MASTER 11: Spiritual breakthroughs, inspired creativity, deep connection with others. Becoming a source of light or guidance. Trust heightened intuition. Balance spiritual ideals with everyday reality. Develop emotional resilience. Keep grounding practices. Allow inspiration to flow without pressure. Nurture self-care and boundaries. BEWARE: Feeling overwhelmed or misunderstood. High expectations of yourself.",
    22: "MASTER 22: Large-scale achievements, leadership, building something significant. Material and spiritual mastery. Laying foundations for legacy. Use power wisely and humbly. Stay focused and disciplined. Balance vision with execution. Stay organized and trust your abilities. Collaborate with strong allies. Remember your higher purpose. BEWARE: Immense pressure, stress, perfectionism. Feeling the weight of responsibility.",
    33: "MASTER 33: A strong focus on relationships, domestic or family responsibilities. A divine call to create beauty and peace around you. BEWARE: Total self-sacrifice and neglecting your own health.",
    13: "KARMIC 13/4: Life demands hard work. Obstacles appear if you try to cut corners. Lesson: Earn success through consistent, grinding effort. AVOID: Procrastination, complaining, giving up too easily.",
    14: "KARMIC 14/5: A year of chaotic change and extreme unpredictability. Tests around self-control, addiction, overindulgence. Lesson: Balance freedom with responsibility. AVOID: Escapism, impulsive behaviour, toxic relationships.",
    16: "KARMIC 16/7: A year of spiritual awakening, breakdowns, or loss. Your ego may be 'shattered' to reveal deeper truth. Lesson: Let go of pride, rebuild from humility. AVOID: Denial, isolation, resisting necessary change.",
    19: "KARMIC 19/1: The year violently pushes independence and leadership onto you. You may feel deeply lonely or completely unsupported - it's intentional. Lesson: Lead with absolute integrity, not ego. AVOID: Controlling others, playing the victim, co-dependence."
}

PM_DETAILS = {
    1: "Action and new initiatives. A month to plant seeds for the future, make key decisions, and assert independence.",
    2: "Patience and cooperation. Focus on relationships, diplomacy, and waiting for previous efforts to gestate.",
    3: "Social expansion and creativity. Excellent for communication, networking, short trips, and self-expression.",
    4: "Structure and discipline. A month to organize finances, focus on heavy workloads, and handle practical matters.",
    5: "Dynamic change and freedom. Expect the unexpected. Great for travel, adapting to new circumstances, and marketing.",
    6: "Family, harmony, and responsibility. Focus on domestic life, aesthetic upgrades, and resolving relationship friction.",
    7: "Introspection and analysis. A month for spiritual growth, research, and stepping back from material pursuits.",
    8: "Financial power and career execution. High energy month for business transactions, authority, and material gains.",
    9: "Completion and release. Tie up loose ends, clear out clutter (physical and emotional), and prepare for a new cycle."
}

PD_DETAILS = {
    1: "Take the lead. A day for independent action and starting tasks.",
    2: "Listen and collaborate. A day for teamwork and maintaining peace.",
    3: "Express yourself. A day for socializing, creativity, and joy.",
    4: "Focus on the details. A day for routine, admin, and hard work.",
    5: "Be adaptable. A day of rapid changes, communication, and movement.",
    6: "Nurture others. A day for family, home duties, and finding balance.",
    7: "Reflect and rest. A day for study, meditation, and quiet observation.",
    8: "Take charge. A day for finances, business decisions, and career power.",
    9: "Let go. A day for finishing tasks, decluttering, and forgiveness."
}

MISSING_ACTIVATION = {
    1: {"rem": "Wear a Red Moule thread on right wrist. Offer water to the Sun daily in a copper vessel.", "act": "Activates the suppressed leadership node. Corrects issues with authority figures (bosses/fathers), cures extreme lack of self-confidence, and injects vital fire energy into a stagnant aura."},
    2: {"rem": "Wear a solid Silver Ring or drink water exclusively from a silver vessel.", "act": "Stabilizes erratic emotional permeability. Invokes the Earth/Water balance, enhancing intuition while preventing severe depressive spirals, extreme overthinking, and mother-related karmic friction."},
    3: {"rem": "Wear a Tulasi Mala or apply a Saffron/Yellow Haldi tilak daily on the forehead.", "act": "Injects Wood element expansion. Cures academic roadblocks, fosters respect from societal peers, and activates the suppressed 'Guru' wisdom node to stop repetitive poor decision making."},
    4: {"rem": "Wear a Tiger's Eye bracelet or wooden beads. Maintain extreme organizational cleanliness.", "act": "Grounds chaotic Rahu energy into structured Wood. Prevents sudden, inexplicable financial hemorrhages and activates unconventional problem-solving abilities."},
    5: {"rem": "Use a Green Aventurine crystal and write strictly with a green pen.", "act": "The most critical Earth anchor. Cures massive communication blockages, removes business stagnation, clears the throat chakra, and activates rapid intellectual processing."},
    6: {"rem": "Wear a Golden Band watch (strictly avoid leather). Use premium floral fragrances daily.", "act": "Activates the Metal/Luxury node. Removes severe blockages in romantic relationships, enhances aesthetic appeal, and artificially generates a frequency that attracts high-tier financial comforts."},
    7: {"rem": "Wear a Silver Band watch. Engage in daily meditation and strictly feed stray dogs.", "act": "Activates the analytical Metal node. Cures chronic mental confusion, grounds overwhelming psychic energy, and removes the persistent, agonizing feeling of being misunderstood by the world."},
    8: {"rem": "Wear Crystal Quartz. Feed ants daily and donate black items/mustard oil on Saturdays.", "act": "Activates the heavy Earth node. Cures systemic, agonizing delays in career progression, instills necessary discipline, and forces the slow accumulation of permanent, unshakeable wealth."},
    9: {"rem": "Wear Red Jasper. Engage in intense physical sports and consciously control temper.", "act": "Activates the Fire node. Removes chronic lethargy, cures the fear of confrontation, and injects the extreme physical courage required to initiate massive, terrifying life changes."}
}

MD_AD_COMBOS = {
    "1&1": "Accomplished with gains from government, foreign travel possible. Work can see obstructions, married life can be plagued by ego-clashes and power struggles.",
    "1&2": "Instability of mind due to sudden change of place/job. Freedom from obstructions, gains from government, but severe risk of poor health to the life partner.",
    "1&3": "Financial improvements, massive gains from business, enemies firmly under control. Secret monetary gains, sudden networking that proves highly lucrative.",
    "1&4": "Spiritual growth through chaos. Think seriously before taking responsibilities; hasty decisions will result in severe losses. Small journeys, painful problems with land/property.",
    "1&8": "Increase in interactions with the opposite sex. Severe warnings for disputes, tax-related government audits, and massive excessive expenditure due to weak health.",
    "2&1": "Tension with authority and financial support from family. A highly sensitive ego and emotional decisions will block money flow, causing severe sleep disturbances.",
    "2&4": "Completion of pending tasks and sudden monetary gains. Severe mental tension from younger siblings and a high risk of driving/travel accidents.",
    "2&8": "Deep karmic phase of emotional maturity. Profound feelings of absolute isolation, career delays, blocked savings, chronic depression, and bone diseases.",
    "3&1": "Smooth business operations, defeated enemies, political success, and distant journeys. Minor precaution regarding humiliation related to children.",
    "3&6": "Continued business success running parallel to massively increased expenditures. Severe strain with the life partner and debt accumulation due to an unchecked ego.",
    "4&4": "Plans materialize with sudden business success. Beware the sudden difficulty of enemies gaining the upper hand and an extreme risk of fire, theft, or scams.",
    "4&8": "Improvement in business heavily reliant on toxic debt. Hatred from family, separation from homeland, and disastrous wrong decisions if ethics are ignored.",
    "5&5": "Academic success, new job opportunities, and success in love. Mandates a strict warning against betrayal by close friends and minor physical injuries.",
    "5&8": "Gradual achievement of targets and religious dominance. Failures in love affairs, lottery gains will precede sudden losses. Alcohol consumption will prove exceptionally fatal.",
    "9&7": "Keep health in strict check, control crippling indecisiveness. Change in place/job possible. Sudden gains from shares trading or risky speculation.",
    "9&8": "Financial improvement and gains in heavy business. Enemies securely under control, satisfactory health. High chances of sudden, unprompted foreign visits.",
    "9&9": "Old problems resolved, legal issues resolved. Job change, success in competitive exams. High indications of acquiring property. WARNING: Severe accident, cuts, burns, or fire loss indicated."
}

DASHAS = [
    {"lord":"Sun","num":1,"dur":1,"traits":"Extreme visibility, leadership, and ego. Surge in social status, promotions, and government opportunities. A critical time to establish your identity. BEWARE: Arrogance will lead to severe isolation and cardiovascular stress."},
    {"lord":"Moon","num":2,"dur":2,"traits":"Emotional, intuitive phase. Happiness derived from domestic life, arts, and nurturing others. WARNING: High risks of emotional dependency, severe mood swings, chest/lung issues, and over-sensitivity leading to heartbreak."},
    {"lord":"Jupiter","num":3,"dur":3,"traits":"Massive expansion, academic excellence, and wealth accumulation through knowledge. A highly auspicious period for marriage, consulting, and learning. CAUTION: Avoid becoming overly preachy, dogmatic, or gaining excessive physical weight (liver issues)."},
    {"lord":"Rahu","num":4,"dur":4,"traits":"Sudden foreign gains, technological breakthroughs, and massive erratic life shifts. SEVERE WARNING: Illusions, betrayal by close ones, financial scams, undiagnosed allergies, and the fatal temptation of unethical shortcuts. Do not gamble."},
    {"lord":"Mercury","num":5,"dur":5,"traits":"Rapid communication, intense networking, and business growth. Excellent period for sales, writing, and travel. CAUTION: Guard against mental restlessness, nervous system exhaustion, skin issues, and engaging in destructive gossip."},
    {"lord":"Venus","num":6,"dur":6,"traits":"Influx of luxury, romance, and artistic success. A period heavily focused on material comforts and aesthetic upgrades. WARNING: High potential for sexual overindulgence, extreme vanity, superficial financial waste, and diabetes/kidney risks."},
    {"lord":"Ketu","num":7,"dur":7,"traits":"Material disconnect protocol. Profound spiritual awakenings, sudden isolation, and karmic unravelling. You will likely lose interest in money and focus entirely on inner peace. WARNING: Misdiagnosed medical ailments and limb pains."},
    {"lord":"Saturn","num":8,"dur":8,"traits":"Severe karmic justice and systemic delays. Long-term stability built on intense discipline, structure, and sheer endurance. WARNING: High likelihood of chronic fatigue, joint pain, depression, and facing the absolute, harsh truth of your past actions."},
    {"lord":"Mars","num":9,"dur":9,"traits":"Immense physical vitality and fast-paced, aggressive success. Action-oriented phase perfect for real estate, engineering, and construction. SEVERE RISK: Accidents, burns, blood-related issues, impulsivity, explosive anger, and violent property disputes."}
]
        
VOCATIONS_MASTER = [
    {"t":"Medical / Surgical","c":[[1,9],[3,7],[1,8],[7],[1,4],[3,9]], "d":"Your matrix aligns with healing, authoritative precision, and deep research, making you naturally suited for medicine, surgery, or high-tier diagnostics."},
    {"t":"Hospital Administration","c":[[5,4],[1,3],[1,7],[9]], "d":"You possess the organizational (4), communicative (5), and humanitarian (9) aspects needed to thrive in medical management, nursing, or clinical logistics."},
    {"t":"Water / Maritime Fields","c":[[2,2],[1,2]], "d":"The heavy Moon (2) influence pulls you towards maritime, liquid-based industries, import-export of fluids, or naval professions."},
    {"t":"Engineering / Technical","c":[[1,9],[3,7],[7,5]], "d":"A combination of logical structure, analytical depth (7), and action (9) gives you the perfect mindset for civil, mechanical, or software engineering."},
    {"t":"Media / Glamour / Arts","c":[[6],[1,7],[6,7],[3,5],[4,6],[6,1],[6,4]], "d":"Venus (6) heavily influences your chart, blessing you with an innate understanding of aesthetics, public appeal, fashion, and creative expression in media."},
    {"t":"Education / Teaching","c":[[3,1],[7,5],[2,3],[2,7],[3,5],[3,7],[3,9],[7,3],[7,9],[9,7]], "d":"Jupiter (3) and Mercury (5) combinations make you a natural philosopher, guide, and communicator, ideal for academics, coaching, and advisory roles."},
    {"t":"Accounts / Banking","c":[[8,5],[7,5],[2,5],[1,5],[4,5],[5,1],[8]], "d":"Saturn's discipline (8) combined with Mercury's intellect (5) gives you unparalleled capability in handling massive finances, audits, and wealth management."},
    {"t":"Leadership / Politics","c":[[1,9],[4],[3,1],[1,8],[1,4],[1,2],[4,1]], "d":"The Sun's authority (1) mixed with mass-handling abilities makes you a natural leader, capable of swaying public opinion, entering politics, or holding CEO roles."},
    {"t":"Lawyer / Legal Advocacy","c":[[9,8],[3,1],[1,7],[4,8],[6,8],[8,3],[8,4],[8,6]], "d":"Your chart supports argumentation, karmic justice (8), and the aggressive pursuit of truth (9), making you a formidable force in legal settings or advocacy."},
    {"t":"Judge / Judiciary","c":[[3,8],[1,7],[3,1],[8]], "d":"A rare blend of Jupiter's wisdom (3) and Saturn's absolute justice (8) grants you the moral and karmic authority to preside over others fairly."},
    {"t":"Sales And Marketing","c":[[8,4],[3,4],[4,8],[4,3]], "d":"Your numbers support strategic persuasion, dynamic networking, and relentless hustle, allowing you to excel in sales targets and market expansions."},
    {"t":"Army / Police / Military","c":[[1,9],[9,4],[1,8],[1,4],[3,9],[8,9],[8,5],[9,1],[9,8],[1,2],[8],[9]], "d":"Mars (9) brings immense physical courage, strict discipline, and a protective instinct, aligning you perfectly with uniformed services or high-stakes defense."},
    {"t":"Property / Real Estate","c":[[2,5],[5,2],[5,8],[2,5,8]], "d":"The Earth element dominance (2, 5, 8) intensely grounds your energy, making you highly successful in dealing with land acquisition, construction, and real estate assets."},
    {"t":"Occult / Research / Astrology","c":[[3,7],[3,1],[7,1],[7,5],[1,7],[8],[2,5],[7,8],[7,9],[8,7],[4,7],[1,3],[2,3],[7,2],[7,3],[2,7],[5,3],[5,7],[9,3],[9,7],[9]], "d":"Ketu (7) and Jupiter (3) grant you profound intuition, mystical understanding, and the rare ability to see beyond the material veil into esoteric or data sciences."},
    {"t":"Iron / Coal / Construction","c":[[8]], "d":"Saturn's absolute dominance (8) heavily ties your fortune to heavy industry, raw earth materials, unrefined labor, and large-scale manufacturing."}
]

ARCHETYPES_MASTER = [
    { "t": "Fame & Social Success", "c": [1,3,9], "m": [], "d": "Satvik nature, aggressive intellect, high-tier administrative potential. Extremely loyal and straightforward, though prone to delayed marriage." },
    { "t": "Business Success", "c": [5,6,7], "m": [], "d": "Creative researcher with robust money management skills. You possess a brilliant business mind but are highly prone to multiple romantic affairs and scandals." },
    { "t": "Hard Work and Success", "c": [2,4,8], "m": [], "d": "A true hero who achieves goals through relentless dedication and sweat. You must exercise extreme physical caution to avoid fire and water accidents." },
    { "t": "Wealth Building", "c": [3,4,7], "m": [], "d": "Destined for immense business success and wealth accumulation. Caution against extreme arrogance and potential hurdles in your early education years." },
    { "t": "Self Confidence", "c": [1,9], "m": [3], "d": "Fearless and highly action-oriented. You are suitable for commanding roles like surgeon or department head, yet prone to reckless, relationship-destroying argumentation." },
    { "t": "Planning & Education", "c": [2,3,6], "m": [], "d": "You possess natural teaching abilities. Your destiny rises significantly post-marriage. Enjoy material wealth, but guard heavily against chronic skin diseases." },
    { "t": "Spiritual Development", "c": [1,7,8], "m": [], "d": "An idealistic humanitarian possessing 'Rajyog'. You will achieve high status but must heed the severe warning of potential mental disturbances post-age 47." },
    { "t": "Quick Decision Making", "c": [4,5,9], "m": [], "d": "You are stubborn, courageous, and highly suited for the military. WARNING: Imprisonment Yog and severe property disputes are indicated. Do not break the law." },
    { "t": "Extreme Determination", "c": [4,8], "m": [2], "d": "You possess a relentless pursuit of your goals regardless of the consequences. This sociopathic drive often causes deep familial disturbances and profound isolation." },
    { "t": "Sun and Rahu", "c": [1,4], "m": [5,7,8,9], "d": "A combination indicating extreme, unchecked ego, wasteful expenditures, heavy financial debts, and continuous, sudden, unexplained career fluctuations." }
]

AVOIDABLE_PROFESSIONS = {
    1: "Avoid all work related to Saturn (8) - Iron, Hardware, Coal, Labor-intensive uncreative fields. The Sun's ego will be crushed and humiliated in pure servitude.",
    2: "Avoid all work related to Saturn (8), Rahu (4), and Mars (9). High-stress, aggressive, or chaotic environments will shatter your emotional peace and lead to severe anxiety.",
    3: "Avoid all work related to Venus (6) - Unrestricted luxury, pure glamour, or superficial aesthetics. Jupiter requires moral substance and depth; superficiality will cause downfall.",
    4: "Avoid all work related to Moon (2) and Mars (9). Highly emotional fields or aggressive physical combat will destabilize your structural approach and cause erratic failures.",
    5: "Favorable for most professions. Highly adaptable. However, avoid extreme isolation or repetitive, non-communicative tasks which will trigger severe nervous restlessness.",
    6: "Avoid all work related to Jupiter (3) and Mars (9). Overly strict academic environments or violent/aggressive fields disturb your need for harmony and will cause depression.",
    7: "Avoid Business Partnerships strictly. The Ketu energy requires independence and solitude to function; partnerships will inevitably lead to betrayal, fraud, or miscommunication.",
    8: "Avoid all work related to Sun (1), Moon (2), and Mars (9). High-visibility ego roles or purely emotional fields clash violently with your karmic requirement for slow, structured labor.",
    9: "Avoid all work related to Moon (2). Purely emotional, passive, or highly sensitive nurturing roles will frustrate your need for explosive action, turning your energy destructive."
}

REMEDIES_DB = {
    1: { "yantra": "Surya Yantra", "mantra": "Om Hraam Hreem Hraum Sah Suryaya Namah (7000 times)", "vastu": "Keep East direction clean and bright; use red/copper décor. Remove clutter from East.", "herbs": "Ginger, cinnamon, sandalwood, saffron.", "music": "Victory songs, motivational anthems, high-frequency chants." },
    2: { "yantra": "Chandra Yantra", "mantra": "Om Shreem Sah Chandraya Namah (11000 times)", "vastu": "Enhance North-East corner with flowing water elements or white flowers.", "herbs": "Fennel, mint, chamomile, aloe.", "music": "Soft romantic, emotional, calming instrumental, water sounds." },
    3: { "yantra": "Guru Yantra", "mantra": "Om Graam Greem Graum Sah Gurave Namah (19000 times)", "vastu": "Keep North direction clutter-free; use yellow or gold items. Establish a study/prayer area here.", "herbs": "Turmeric, saffron, frankincense, sage.", "music": "Joyful, creative, upbeat classical, Vedic chanting." },
    4: { "yantra": "Rahu Yantra", "mantra": "Om Bhraam Bhreem Sah Rahave Namah (18000 times)", "vastu": "Strengthen South-West corner with heavy, immovable furniture. Repair leaking taps immediately.", "herbs": "Camphor, asafoetida, licorice, garlic.", "music": "Structured, rhythmic beats or complex, mathematically precise classical." },
    5: { "yantra": "Budh Yantra", "mantra": "Om Braam Breem Braum Sah Budhaya Namah (9000 times)", "vastu": "Use North-West area for movement; avoid heavy clutter there. Add green plants.", "herbs": "Basil, cardamom, lavender, mint.", "music": "Travel-themed, freedom-inspiring, high-tempo acoustic." },
    6: { "yantra": "Shukra Yantra", "mantra": "Om Draam Dreem Draum Sah Shukraya Namah (16000 times)", "vastu": "Keep South-East immaculately clean; use fresh flowers or rose/jasmine fragrance diffusers.", "herbs": "Rose, vanilla, holy basil, cardamom.", "music": "Love songs, vocal harmony, acoustic guitar, piano, sensual rhythms." },
    7: { "yantra": "Ketu Yantra", "mantra": "Om Sraam Sreem Sraum Sah Ketave Namah (17000 times)", "vastu": "Use West direction for meditation or spiritual items. Keep it dimly lit and quiet.", "herbs": "Sage, myrrh, deep roots, ashwagandha.", "music": "Spiritual chants, deep instrumental, flutes, binaural beats (theta waves)." },
    8: { "yantra": "Shani Yantra", "mantra": "Om Praam Preem Sah Shanaishcharaya Namah (23000 times)", "vastu": "Keep South direction well-lit; strictly avoid damp, dark, or dirty corners in the South.", "herbs": "Black pepper, nettle, palo santo, clove.", "music": "Empowerment, resilience themes, heavy bass anthems, slow tribal drums." },
    9: { "yantra": "Mangal Yantra", "mantra": "Om Kraam Kreem Kraum Sah Mangalaya Namah (10000 times)", "vastu": "Use South-East corner for physical activity or gym equipment; add bright red hues.", "herbs": "Garlic, chili, sweetgrass, ashoka.", "music": "Inspirational, humanitarian, high-energy rock, intense workout tracks." }
}

UPLIFT_DATA = {
    1:"Offer Water to Sun daily in a copper vessel. Donate red lentils on Sundays to cure ego blocks.", 
    2:"Offer Water/Milk to Lord Shiva on Mondays. Drink water exclusively from a solid silver glass to cure anxiety.",
    3:"Apply Saffron/Haldi Tilak daily. Respect teachers and elders. Donate yellow sweets on Thursdays.", 
    4:"Feed crows or street dogs daily. Keep a solid square silver piece in your wallet. Strictly avoid alcohol and gambling.",
    5:"Water Green Broad-leaf Plants daily. Donate green moong dal on Wednesdays. Feed green grass to cows.", 
    6:"Use premium quality fragrances/perfumes daily. Donate white sweets or clothes to young girls on Fridays.",
    7:"Meditate daily for 15 minutes. Feed stray dogs regularly. Donate black and white blankets to the homeless.", 
    8:"Donate mustard oil on Saturdays. Chant Shani Chalisa. Feed black ants with sugar/flour mixture.",
    9:"Exercise vigorously daily to burn off excess Mars energy. Maintain strong fraternal relations. Donate blood if healthy."
}
CRYSTAL_DATA = {1:"Ruby",2:"Moonstone",3:"Citrine",4:"Tiger's Eye",5:"Emerald",6:"Rose Quartz",7:"Amethyst",8:"Lapis Lazuli",9:"Red Coral"}
SEVA_DATA = {
    1:"Donate red clothes to the poor or sponsor meals for orphaned children to balance solar ego.",
    2:"Serve water or soft food to elderly women/mothers to balance lunar emotional fluctuations.",
    3:"Volunteer at children's educational programs or donate books to enhance Jupiter's wisdom.",
    4:"Perform heavy physical labor in a temple/church/mosque or clean public spaces to ground Rahu's chaos.",
    5:"Teach underprivileged children or assist in communication/learning activities to sharpen Mercury.",
    6:"Care for injured animals, sponsor hospital beds, or donate cosmetics/clothes to balance Venus.",
    7:"Support spiritual charities, monasteries, or feed the physically disabled to appease Ketu's karmic debt.",
    8:"Assist severe legal hardship, support the blind, or donate footwear to appease Saturn's justice.",
    9:"Engage in social service for marginalized groups, support veterans, or donate to blood banks to channel Mars."
}

def get_success_rate(mulank, py):
    matrix = {
        1: {1: "99%", 2: "91-99%", 3: "91%", 4: "80-91%", 5: "99%", 6: "91%", 7: "70-80%", 8: "Negative", 9: "99%"},
        2: {1: "50-60%", 2: "40-50%", 3: "30-40%", 4: "20%", 5: "50%", 6: "30%", 7: "20-30%", 8: "Negative", 9: "20%"},
        3: {1: "50-99%", 2: "30-91%", 3: "40-200%", 4: "30-80%", 5: "30-99%", 6: "Negative", 7: "20-99%", 8: "20-80%", 9: "20-80%"},
        4: {1: "91-99%", 2: "20-30%", 3: "70%", 4: "99%", 5: "91-99%", 6: "80-91%", 7: "99%", 8: "99%", 9: "50%"},
        5: {1: "99%", 2: "99%", 3: "91-99%", 4: "80%", 5: "99%", 6: "91-99%", 7: "80%", 8: "80-91%", 9: "80-91%"},
        6: {1: "91-99%", 2: "70-80%", 3: "Negative", 4: "80 Above", 5: "99%", 6: "99%", 7: "99%", 8: "70-80%", 9: "60%"},
        7: {1: "40-80%", 2: "30-80%", 3: "30-99%", 4: "40-99%", 5: "30-80%", 6: "40-50%", 7: "20-99%", 8: "20-80%", 9: "20-80%"},
        8: {1: "Negative", 2: "Negative", 3: "70-80%", 4: "99%", 5: "80-91%", 6: "80-91%", 7: "70%", 8: "99%", 9: "80%"},
        9: {1: "50%", 2: "30%", 3: "40-50%", 4: "30%", 5: "50%", 6: "10-20%", 7: "30-40%", 8: "50%", 9: "60-70%"}
    }
    return matrix.get(mulank, {}).get(py, "Context Dependent")

# ==========================================
# 2. EXACT TIME & DATE MATH FUNCTIONS
# ==========================================
def sum_digits(n):
    return sum(int(d) for d in str(n) if d.isdigit())

def reduce_to_digit(n):
    c = sum_digits(n) if isinstance(n, str) else n
    k, m = None, None
    while c > 9:
        if c in [10, 13, 14, 16, 19]: k = c
        if c in [11, 22, 33]: m = c
        c = sum_digits(c)
    return {'reduced': c, 'karmic': k, 'master': m}

def get_sunrise_approx(date_obj, lat=28.6139, lon=77.2090):
    start = datetime(date_obj.year, 1, 1)
    day_of_year = (date_obj - start).days + 1
    lat_rad = math.radians(lat)
    B = (360 / 365) * (day_of_year - 81) * math.radians(1)
    declination = 23.45 * math.sin(B) * math.radians(1)
    hour_angle = math.degrees(math.acos(-math.tan(lat_rad) * math.tan(declination)))
    noon = 720 + (82.5 - lon) * 4
    return {'sunrise': int((noon - (hour_angle * 4)) * 60), 'sunset': int((noon + (hour_angle * 4)) * 60)}

def fetch_astro(city, dob_str):
    try:
        geo_url = f"https://geocoding-api.open-meteo.com/v1/search?name={urllib.parse.quote(city)}&count=1&format=json"
        req = urllib.request.Request(geo_url, headers={'User-Agent': 'AVE-Engine'})
        with urllib.request.urlopen(req) as response:
            geo_data = json.loads(response.read().decode())
            if not geo_data.get('results'): return None
            
            lat = geo_data['results'][0]['latitude']
            lng = geo_data['results'][0]['longitude']
            tz = geo_data['results'][0]['timezone']
            name = geo_data['results'][0]['name']
            
            d = datetime.strptime(dob_str, "%Y-%m-%d")
            d_prev = d - timedelta(days=1)
            d_next = d + timedelta(days=1)
            
            is_hist = d < (datetime.now() - timedelta(days=14))
            base = 'https://archive-api.open-meteo.com/v1/archive' if is_hist else 'https://api.open-meteo.com/v1/forecast'
            
            astro_url = f"{base}?latitude={lat}&longitude={lng}&daily=sunrise,sunset&timezone={urllib.parse.quote(tz)}&start_date={d_prev.strftime('%Y-%m-%d')}&end_date={d_next.strftime('%Y-%m-%d')}"
            
            req_astro = urllib.request.Request(astro_url, headers={'User-Agent': 'AVE-Engine'})
            with urllib.request.urlopen(req_astro) as a_res:
                a_data = json.loads(a_res.read().decode())
                
                def parse_secs(iso_str):
                    dt = datetime.fromisoformat(iso_str)
                    return dt.hour * 3600 + dt.minute * 60 + dt.second

                return {
                    'prev_sunrise': parse_secs(a_data['daily']['sunrise'][0]),
                    'prev_sunset': parse_secs(a_data['daily']['sunset'][0]),
                    'sunrise': parse_secs(a_data['daily']['sunrise'][1]),
                    'sunset': parse_secs(a_data['daily']['sunset'][1]),
                    'next_sunrise': parse_secs(a_data['daily']['sunrise'][2]),
                    'label': f"Live API Sync: {name} ({'Archive' if is_hist else 'Forecast'})",
                    'live': True
                }
    except Exception as e:
        return None

def add_astrological_ymd(start_date, y, m, d):
    new_y = start_date.year + y
    new_m = start_date.month + m
    while new_m > 12:
        new_y += 1
        new_m -= 12
    max_d = calendar.monthrange(new_y, new_m)[1]
    new_dt = start_date.replace(year=new_y, month=new_m, day=min(start_date.day, max_d))
    new_dt += timedelta(days=d)
    return new_dt

def format_fractional_days(days_float):
    d = int(days_float)
    rem_h = (days_float - d) * 24
    h = int(rem_h)
    rem_m = (rem_h - h) * 60
    m = int(rem_m)
    rem_s = (rem_m - m) * 60
    s = int(round(rem_s))
    if s == 60:
        s = 0; m += 1
    if m == 60:
        m = 0; h += 1
    if h == 24:
        h = 0; d += 1
    return f"{d}d {h}h {m}m {s}s"

def calculate_dasha_timeline(dob_date, target_date, mulank):
    if target_date < dob_date: target_date = dob_date
        
    age_years = target_date.year - dob_date.year
    if target_date.month < dob_date.month or (target_date.month == dob_date.month and target_date.day < dob_date.day):
        age_years -= 1
    if age_years < 0: age_years = 0

    cycle_count = age_years // 45
    cycle_start_year = dob_date.year + (cycle_count * 45)
    
    current_md = None
    md_start = None
    active_md_idx = 0
    acc_years = 0
    
    start_md_idx = mulank - 1
    
    for i in range(len(DASHAS)):
        idx = (start_md_idx + i) % len(DASHAS)
        md = DASHAS[idx]
        
        try:
            s_date = dob_date.replace(year=cycle_start_year + acc_years)
        except ValueError:
            s_date = dob_date.replace(year=cycle_start_year + acc_years, day=28)
            
        try:
            e_date = dob_date.replace(year=cycle_start_year + acc_years + md["dur"])
        except ValueError:
            e_date = dob_date.replace(year=cycle_start_year + acc_years + md["dur"], day=28)
        
        if s_date <= target_date < e_date:
            current_md = md
            md_start = s_date
            active_md_idx = idx
            break
        acc_years += md["dur"]
        
    if not current_md:
        active_md_idx = (start_md_idx + 8) % len(DASHAS)
        current_md = DASHAS[active_md_idx]
        try:
            md_start = dob_date.replace(year=cycle_start_year + 45 - current_md["dur"])
        except ValueError:
            md_start = dob_date.replace(year=cycle_start_year + 45 - current_md["dur"], day=28)
            
    ad_start = md_start
    current_ad = None
    current_ad_start = None
    current_ad_end = None
    ad_table = []
    
    acc_y, acc_m, acc_d = 0, 0, 0
    
    for i in range(len(DASHAS)):
        ad = DASHAS[(active_md_idx + i) % len(DASHAS)]
        days = current_md["dur"] * ad["dur"] * 8
        
        y_add = days // 360
        m_add = (days % 360) // 30
        d_add = (days % 360) % 30
        
        acc_d += d_add
        acc_m += m_add
        acc_y += y_add
        
        acc_m += acc_d // 30
        acc_d = acc_d % 30
        acc_y += acc_m // 12
        acc_m = acc_m % 12
        
        ad_end = add_astrological_ymd(md_start, acc_y, acc_m, acc_d)
        
        ad_table.append({
            "lord": ad["lord"],
            "num": ad["num"],
            "y": y_add, "m": m_add, "d": d_add,
            "start": ad_start.strftime("%d/%m/%Y"),
            "end": ad_end.strftime("%d/%m/%Y")
        })
        
        if ad_start <= target_date < ad_end:
            current_ad = ad
            current_ad_start = ad_start
            current_ad_end = ad_end
            
        ad_start = ad_end
        
    if not current_ad:
        current_ad = DASHAS[(active_md_idx - 1) % len(DASHAS)]
        current_ad_start = datetime.strptime(ad_table[-1]['start'], "%d/%m/%Y").date()
        current_ad_end = datetime.strptime(ad_table[-1]['end'], "%d/%m/%Y").date()
        
    try:
        md_end_date = md_start.replace(year=md_start.year + current_md["dur"])
    except ValueError:
        md_end_date = md_start.replace(year=md_start.year + current_md["dur"], day=28)
        
    # ==========================================
    # CALCULATE PRATYANDASHA (PD) AND SOOKSHMADASHA (SD)
    # ==========================================
    if isinstance(current_ad_start, str):
        current_ad_start = datetime.strptime(current_ad_start, "%d/%m/%Y").date()
    if isinstance(current_ad_end, str):
        current_ad_end = datetime.strptime(current_ad_end, "%d/%m/%Y").date()

    ad_start_dt = datetime.combine(current_ad_start, datetime.min.time())
    ad_end_dt = datetime.combine(current_ad_end, datetime.min.time())
    target_dt = datetime.combine(target_date, datetime.min.time())

    total_ad_days = (ad_end_dt - ad_start_dt).total_seconds() / 86400.0
    pd_unit = total_ad_days / 45.0
    pd_start_idx = next(i for i, d in enumerate(DASHAS) if d['num'] == current_ad['num'])
    
    pd_table = []
    acc_pd_days = 0
    current_pd = None
    current_pd_start = None
    current_pd_end = None

    for i in range(len(DASHAS)):
        lord = DASHAS[(pd_start_idx + i) % len(DASHAS)]
        start_dt = ad_start_dt + timedelta(days=acc_pd_days)
        pd_days_duration = pd_unit * lord['dur']
        acc_pd_days += pd_days_duration
        end_dt = ad_start_dt + timedelta(days=acc_pd_days)
        
        pd_table.append({
            "lord": lord['lord'],
            "num": lord['num'],
            "dur_str": format_fractional_days(pd_days_duration),
            "start_dt": start_dt,
            "end_dt": end_dt,
            "start": start_dt.strftime("%d/%m/%Y"),
            "end": end_dt.strftime("%d/%m/%Y")
        })
        
        if start_dt <= target_dt < end_dt:
            current_pd = lord
            current_pd_start = start_dt
            current_pd_end = end_dt

    if not current_pd and pd_table:
        current_pd = DASHAS[(pd_start_idx - 1) % len(DASHAS)]
        current_pd_start = pd_table[-1]['start_dt']
        current_pd_end = pd_table[-1]['end_dt']

    total_pd_days = (current_pd_end - current_pd_start).total_seconds() / 86400.0
    sd_unit = total_pd_days / 45.0
    sd_start_idx = next(i for i, d in enumerate(DASHAS) if d['num'] == current_pd['num'])
    
    sd_table = []
    acc_sd_days = 0
    current_sd = None
    current_sd_start = None
    current_sd_end = None

    for i in range(len(DASHAS)):
        lord = DASHAS[(sd_start_idx + i) % len(DASHAS)]
        start_dt = current_pd_start + timedelta(days=acc_sd_days)
        sd_days_duration = sd_unit * lord['dur']
        acc_sd_days += sd_days_duration
        end_dt = current_pd_start + timedelta(days=acc_sd_days)
        
        sd_table.append({
            "lord": lord['lord'],
            "num": lord['num'],
            "dur_str": format_fractional_days(sd_days_duration),
            "start_dt": start_dt,
            "end_dt": end_dt,
            "start": start_dt.strftime("%d/%m/%Y"),
            "end": end_dt.strftime("%d/%m/%Y")
        })
        
        if start_dt <= target_dt < end_dt:
            current_sd = lord
            current_sd_start = start_dt
            current_sd_end = end_dt
            
    if not current_sd and sd_table:
        current_sd = DASHAS[(sd_start_idx - 1) % len(DASHAS)]
        current_sd_start = sd_table[-1]['start_dt']
        current_sd_end = sd_table[-1]['end_dt']

    return {
        "md": current_md, "ad": current_ad,
        "md_start": md_start.strftime('%d/%m/%Y'), "md_end": md_end_date.strftime('%d/%m/%Y'),
        "ad_start": current_ad_start.strftime('%d/%m/%Y') if not isinstance(current_ad_start, str) else current_ad_start,
        "ad_end": current_ad_end.strftime('%d/%m/%Y') if not isinstance(current_ad_end, str) else current_ad_end,
        "ad_table": ad_table,
        "pd": current_pd, "pd_start": current_pd_start.strftime('%d/%m/%Y'), "pd_end": current_pd_end.strftime('%d/%m/%Y'),
        "pd_table": pd_table,
        "sd": current_sd, "sd_start": current_sd_start.strftime('%d/%m/%Y'), "sd_end": current_sd_end.strftime('%d/%m/%Y'),
        "sd_table": sd_table
    }

# ==========================================
# 3. STREAMLIT UI & LOGIC INTEGRATION
# ==========================================
st.title("Aristo Voyages Engine (AVE)")
st.markdown("### Certified Professional Numerology Analysis Engine")

with st.sidebar:
    st.header("Client Intake Form")
    name = st.text_input("Full Name", value="")
    dob = st.date_input("Date of Birth", value=None, min_value=date(1900, 1, 1), max_value=date.today(), format="DD/MM/YYYY")
    tob_input = st.text_input("Time of Birth (HH:MM or HH:MM:SS)", placeholder="e.g. 14:30 or 14:30:45")
    city = st.text_input("City of Birth", value="")
    manual_sunrise_input = st.text_input("Manual Sunrise (HH:MM or HH:MM:SS) - Overrides API", placeholder="e.g. 06:15 or 06:15:30")
    target_date = st.date_input("Target Date For Prediction", value=date.today(), format="DD/MM/YYYY")
    run_btn = st.button("Initialize AVE Engine", type="primary", use_container_width=True)

if run_btn:
    if not name or dob is None or not tob_input or not city:
        st.error("Please complete all required fields (Name, DOB, TOB, City). Ensure time is formatted correctly.")
        st.stop()

    try:
        tob_parts = tob_input.split(':')
        th = int(tob_parts[0])
        tm = int(tob_parts[1])
        ts = int(tob_parts[2]) if len(tob_parts) > 2 else 0
        if not (0 <= th <= 23 and 0 <= tm <= 59 and 0 <= ts <= 59): raise ValueError()
    except:
        st.error("Invalid Time of Birth. Please use 24-hour HH:MM or HH:MM:SS format (e.g. 14:30 or 14:30:45).")
        st.stop()

    ms_secs = None
    if manual_sunrise_input:
        try:
            ms_parts = manual_sunrise_input.split(':')
            mh = int(ms_parts[0])
            mm = int(ms_parts[1])
            ms_s = int(ms_parts[2]) if len(ms_parts) > 2 else 0
            if not (0 <= mh <= 23 and 0 <= mm <= 59 and 0 <= ms_s <= 59): raise ValueError()
            ms_secs = mh * 3600 + mm * 60 + ms_s
        except:
            st.error("Invalid Manual Sunrise. Please use 24-hour HH:MM or HH:MM:SS format.")
            st.stop()

    dob_str = dob.strftime("%Y-%m-%d")
    y, m, d = dob.year, dob.month, dob.day

    with st.spinner("Pinging Astronomical Servers and Calculating Core Matrix..."):
        
        mulank_data = reduce_to_digit(d)
        bhagyank_data = reduce_to_digit(dob_str.replace('-', ''))
        mulank = mulank_data['reduced']
        bhagyank = bhagyank_data['reduced']
        karmicD = mulank_data['karmic']
        masterM = mulank_data['master']
        masterN = bhagyank_data['master']

        exp_total, heart_total, pers_total = 0, 0, 0
        name_breakdown = []
        
        for char in name.upper():
            if char.isalpha():
                val = CHALDEAN.get(char, 0)
                is_vowel = char in VOWELS
                exp_total += val
                if is_vowel: heart_total += val
                else: pers_total += val
                name_breakdown.append({'char': char, 'val': val, 'vowel': is_vowel})
            elif char == ' ':
                name_breakdown.append({'char': ' ', 'val': '', 'vowel': False, 'space': True})
        
        exp_red_data = reduce_to_digit(exp_total)
        heart_red_data = reduce_to_digit(heart_total)
        pers_red_data = reduce_to_digit(pers_total)
        
        # Apply Master Number Non-Reduction Rule
        exp_final = exp_red_data['master'] if exp_red_data['master'] else exp_red_data['reduced']
        heart_final = heart_red_data['master'] if heart_red_data['master'] else heart_red_data['reduced']
        pers_final = pers_red_data['master'] if pers_red_data['master'] else pers_red_data['reduced']
        
        exp_red = exp_red_data['reduced']
        heart_red = heart_red_data['reduced']
        pers_red = pers_red_data['reduced']

        astro = None
        if ms_secs is not None:
            astro = {'sunrise': ms_secs, 'sunset': ms_secs + 43200, 'prev_sunset': ms_secs + 43200, 'next_sunrise': ms_secs, 'label': f'Manual Anchor: {manual_sunrise_input}'}
            st.toast("Using Manual Sunrise Anchor", icon="✅")
        else:
            astro = fetch_astro(city, dob_str)
            if astro:
                st.toast(astro['label'], icon="📡")
            else:
                ap = get_sunrise_approx(dob)
                astro = {'sunrise': ap['sunrise'], 'sunset': ap['sunset'], 'prev_sunset': 1080 * 60, 'next_sunrise': 360 * 60, 'label': 'Mathematical Backup'}
                st.toast("API Offline/Rate Limited. Using Mathematical Approximation.", icon="⚠️")

        t_secs = th * 3600 + tm * 60 + ts
        day_w = dob.weekday() 
        day_map = {6:1, 0:2, 1:9, 2:5, 3:3, 4:6, 5:8}
        
        if ms_secs is not None:
            if t_secs < ms_secs:
                s_p = (86400 - ms_secs) + t_secs
                day_w = (day_w - 1) % 7
            else:
                s_p = t_secs - ms_secs
        else:
            if astro and astro.get('live'):
                if t_secs < astro['sunrise']:
                    s_p = (86400 - astro.get('prev_sunrise', astro['sunrise'])) + t_secs
                    day_w = (day_w - 1) % 7
                else:
                    s_p = t_secs - astro['sunrise']
            else:
                if t_secs < astro['sunrise']:
                    s_p = (86400 - astro['sunrise']) + t_secs
                    day_w = (day_w - 1) % 7
                else:
                    s_p = t_secs - astro['sunrise']

        ruling_planet = day_map[day_w]
        
        h_i = int(s_p // 3600)
        seq = [1, 6, 5, 2, 8, 3, 9]
        start_idx = seq.index(ruling_planet)
        hora_num = seq[(start_idx + h_i) % 7]

        # Exact Navansh Logic: Evaluates purely off the clock minutes and seconds of Time of Birth
        secs_for_navansh = tm * 60 + ts
        if secs_for_navansh == 0:
            navansh_index = 0
        else:
            navansh_index = min(8, int((secs_for_navansh - 1) // 400))
            
        n_map = { 1:[1,6,5,7,8,3,9,4,6], 2:[7,8,3,9,1,6,5,2,8], 9:[9,4,6,5,7,8,3,9,1], 5:[5,7,8,3,9,4,6,5,2], 3:[3,9,1,6,5,2,8,3,9], 6:[6,5,7,8,3,9,1,6,5], 8:[8,3,9,4,6,5,7,8,3] }
        navansh_num = n_map.get(hora_num, [1]*9)[navansh_index]

        mins_elapsed = int(secs_for_navansh // 60)
        secs_elapsed = int(secs_for_navansh % 60)
        elapsed_time_str = f"{mins_elapsed:02d}m {secs_elapsed:02d}s"

        grid_str = dob_str.replace("-", "")
        grid_raw = [int(x) for x in grid_str if x != '0'] + [mulank, bhagyank, hora_num, navansh_num]
        grid_arr = [x for x in grid_raw if 1 <= x <= 9]
        
        def has(nums): return all(n in grid_arr for n in nums)
        def miss(nums): return not any(n in grid_arr for n in nums)
        
        freq = {}
        for n in grid_arr: freq[n] = freq.get(n, 0) + 1
        repetitive = [k for k, v in freq.items() if v > 1]

        comp_planes = []
        part_planes = []
        weak_planes = []
        empty_planes = []

        for k, v in PLANES_DATA.items():
            nums = [int(x) for x in k.split(',')]
            present = [n for n in nums if n in grid_arr]
            missing = [n for n in nums if n not in grid_arr]
            
            if len(missing) == 0:
                comp_planes.append({"t": v['n'], "d": v['full']})
            elif len(missing) == 1:
                part_planes.append({"t": v['n'], "m": missing[0], "d": v['miss_1'][missing[0]], "p": ", ".join(map(str, present))})
            elif len(missing) == 2:
                weak_planes.append({"t": v['n'], "p": present[0] if present else "None", "d": v['only_1'][present[0]] if present else "", "m": ", ".join(map(str, missing))})
            else:
                empty_planes.append({"t": v['n'], "d": v['empty']})

        for k, v in SMALL_ROWS_DATA.items():
            nums = [int(x) for x in k.split(',')]
            if has(nums): comp_planes.append({"t": f"Small Row - {v['n']}", "d": v['d']})

        archetypes = []
        for arch in ARCHETYPES_MASTER:
            if has(arch['c']) and (len(arch['m']) == 0 or miss(arch['m'])):
                archetypes.append(arch)

        yogas = []
        if bhagyank in COMPAT.get(mulank, {}).get('f', []): yogas.append({"t": "Mukti Yoga", "d": "Desires and destiny perfectly align. This generates a natural pathway to spiritual detachment and singular life focus. You will not face internal conflict regarding your goals."})
        if mulank in [1,3,5,6] and bhagyank in [1,3,5,6]: yogas.append({"t": "Bhagya Yoga", "d": "Extraordinary luck and fame. Success comes to you with significantly less friction than others experience. You are shielded from the worst of material sufferings."})
        if has([7,9]): yogas.append({"t": "Vairagya Yoga", "d": "Promotes renunciation, self-discipline, and inner spiritual growth. You will likely walk away from material success at your peak to find deeper meaning."})
        if (masterM or masterN) and has([1,3,6]): yogas.append({"t": "Raja Yoga", "d": "Immense authority, high social status, and absolute dominance in governance or corporate structures. You are destined to rule."})
        if has([1,3,5]): yogas.append({"t": "Sahaj Gaja-Kesari Yoga", "d": "Lion-like ascent to authority, academic dominance, and philosophical leadership. Your intelligence and voice will command massive respect."})

        doshas = []
        kalsarpa = (freq.get(4,0)>1 or freq.get(7,0)>1) or has([4,7]) or (4 in COMPAT.get(mulank, {}).get('e', [])) or (4 in COMPAT.get(bhagyank, {}).get('e', []))
        if kalsarpa: doshas.append({"t": "Kalsarpa Dosha", "d": "Shadow planet dominance. Creates recurrent struggles, severe illusions, and sudden life disruptions. Success is often violently delayed until mid-life. You must avoid trusting people blindly."})
        
        bandhan = has([9,5,4]) or has([8,4]) or has([8,7]) or has([9,4]) or has([8,4,6]) or (karmicD and (has([8]) or has([4])))
        if bandhan: doshas.append({"t": "Bandhan Yoga", "d": "CATASTROPHIC FLAG. High probability of legal confinement, aggressive lawsuits, financial entrapment, or prolonged hospital stays. You must strictly avoid all illegalities and unethical shortcuts."})
        
        putra = (bhagyank in COMPAT.get(mulank, {}).get('e', [])) or (len([n for n in [2,4,7,8] if n in grid_arr]) >= 3) or (miss([2]) and miss([6]))
        if putra: doshas.append({"t": "Putra Dosha", "d": "Targets lineage, progeny, and family dynamics. Indicates massive obstacles in maintaining peace with offspring, or medical delays in family expansion. Generates high domestic chaos."})

        vocs = [v for v in VOCATIONS_MASTER if any(all(num in grid_arr for num in combo) for combo in v['c'])]
        avoid_career = AVOIDABLE_PROFESSIONS.get(mulank, "Universal adaptability suggested. No highly restrictive parameters.")

        timeline_data = calculate_dasha_timeline(dob, target_date, mulank)
        cMD = timeline_data["md"]
        cAD = timeline_data["ad"]
        
        md_ad_key = f"{cMD['num']}&{cAD['num']}" if cMD and cAD else ""
        md_ad_desc = MD_AD_COMBOS.get(md_ad_key, "Blended planetary frequency. The macro-theme of the Mahadasha is nuanced by the micro-desires of the Antardasha Lord. Maintain ethical balance.")

        target_year_for_py = target_date.year
        if target_date.month < m or (target_date.month == m and target_date.day < d):
            target_year_for_py -= 1
            
        py_raw_str = str(d) + str(m) + str(target_year_for_py)
        py_data = reduce_to_digit(py_raw_str)
        py = py_data['reduced']
        py_karmic = py_data['karmic']
        py_master = py_data['master']
        
        pm_raw = py + target_date.month
        pm = reduce_to_digit(pm_raw)['reduced']
        
        day_total_raw = sum_digits(target_date.day) + sum_digits(target_date.month) + sum_digits(target_date.year)
        day_total = reduce_to_digit(day_total_raw)['reduced']
        
        pd_raw = py + pm + day_total
        pd = reduce_to_digit(pd_raw)['reduced']

        missing_nums = [n for n in range(1, 10) if n not in grid_arr]
        missing_acts = [{"n": n, "rem": MISSING_ACTIVATION[n]['rem'], "act": MISSING_ACTIVATION[n]['act'], "trait": MISSING_TRAITS[n]} for n in missing_nums if n in MISSING_ACTIVATION]
        
        rep_traits = []
        for n in repetitive:
            count = min(freq[n], 4)
            rep_traits.append({"n": n, "count": freq[n], "desc": REPETITIVE_TRAITS[n][count]})

        db_rem = REMEDIES_DB.get(mulank, {"yantra": "Harmony Yantra", "mantra": "Om Shanti", "vastu": "Cleanliness", "herbs": "General", "music": "Calm"})
        crys = list(set([CRYSTAL_DATA.get(mulank), CRYSTAL_DATA.get(bhagyank)] + [CRYSTAL_DATA.get(n) for n in missing_nums]))
        crys = [c for c in crys if c]

        # Overarching Text
        nature_text = f"As a Mulank {mulank} ({NATURE_MAP[mulank]['l']}), the core architecture of your psyche is built upon principles of being {NATURE_MAP[mulank]['c'].lower()}. The root of your life's internal challenges often stems from {NATURE_MAP[mulank]['root'].lower()} However, your overarching life trajectory, guided by Bhagyank {bhagyank} ({NATURE_MAP[bhagyank]['l']}), continuously pulls you toward lessons of being {NATURE_MAP[bhagyank]['c'].lower()}. When successfully mastered, this combination {NATURE_MAP[mulank]['res'].lower()} Currently, your grid is further shaped by the presence of {len(comp_planes)} complete planes and {len(yogas)} auspicious yogas."
        
        # ==========================================
        # BUILD HTML DOSSIER FOR CASE REPORT TAB (SAFE FORMATTING)
        # ==========================================
        
        def render_grid_cell(num):
            cnt = freq.get(num, 0)
            color = "#1e3a8a" if cnt > 0 else "#94a3b8"
            weight = "900" if cnt > 0 else "400"
            bg = "#e0e7ff" if cnt > 0 else "#f8fafc"
            txt = str(num) * cnt if cnt > 0 else str(num)
            if cnt == 0: txt = ""
            return f'<td style="border: 2px solid #1e3a8a; background-color: {bg}; color: {color}; font-weight: {weight}; height: 60px; text-align: center; vertical-align: middle; font-size: 24px;">{txt}</td>'

        comp_planes_html = "".join([f"<li><strong>{p['t']}:</strong> {p['d']}</li>" for p in comp_planes]) if comp_planes else "<li><i>No complete planes generated in the core matrix.</i></li>"
        part_planes_html = "".join([f"<li><strong style='color:#b91c1c;'>{p['t']} (Missing {p['m']}):</strong> {p['d']}</li>" for p in part_planes]) if part_planes else "<li><i>No partially fractured planes detected.</i></li>"
        weak_planes_html = "".join([f"<li><strong style='color:#b91c1c;'>{p['t']} (Missing {p['m']}):</strong> {p['d']}</li>" for p in weak_planes]) if weak_planes else "<li><i>No weak planes detected.</i></li>"
        empty_planes_html = "".join([f"<li><strong style='color:#7f1d1d;'>{p['t']}:</strong> {p['d']}</li>" for p in empty_planes]) if empty_planes else "<li><i>No empty planes detected.</i></li>"
        
        rep_html = "".join([f"<li><strong>Number {r['n']} (x{r['count']}):</strong> {r['desc']}</li>" for r in rep_traits]) if rep_traits else "<li><i>No excessive repetitive nodes detected.</i></li>"
        
        yogas_html = "".join([f"<li><strong>{y['t']}:</strong> {y['d']}</li>" for y in yogas])
        arch_html = "".join([f"<li><strong>{a['t']}:</strong> {a['d']}</li>" for a in archetypes])
        combo_yogas_html = yogas_html + arch_html if (yogas_html or arch_html) else "<li><i>No specific dynamic yogas or archetypes triggered.</i></li>"
        doshas_html = "".join([f"<li>⚠ {d['t']}: {d['d']}</li>" for d in doshas]) if doshas else "<li><i style='color: #15803d; font-weight: normal;'>No severe malefic doshas detected.</i></li>"
        vocs_html = "".join([f"<li><strong>{v['t']}:</strong> {v['d']}</li>" for v in vocs]) if vocs else "<li><i>Universal adaptability. No restrictive professional Karakas detected.</i></li>"
        
        ad_rows_html = ""
        for atb in timeline_data['ad_table']:
            is_active = "background-color: #e0e7ff; font-weight: bold;" if atb['lord'] == cAD['lord'] else ""
            ad_rows_html += f"<tr style=\"{is_active}\"><td style=\"padding: 6px; border: 1px solid #cbd5e1;\">{atb['lord']} ({atb['num']})</td><td style=\"padding: 6px; border: 1px solid #cbd5e1; text-align: center;\">{atb['y']}</td><td style=\"padding: 6px; border: 1px solid #cbd5e1; text-align: center;\">{atb['m']}</td><td style=\"padding: 6px; border: 1px solid #cbd5e1; text-align: center;\">{atb['d']}</td><td style=\"padding: 6px; border: 1px solid #cbd5e1;\">{atb['start']}</td><td style=\"padding: 6px; border: 1px solid #cbd5e1;\">{atb['end']}</td></tr>"

        pd_rows_html = ""
        for ptb in timeline_data['pd_table']:
            is_active = "background-color: #e0f2fe; font-weight: bold;" if ptb['lord'] == timeline_data['pd']['lord'] else ""
            pd_rows_html += f"<tr style=\"{is_active}\"><td style=\"padding: 6px; border: 1px solid #cbd5e1;\">{ptb['lord']} ({ptb['num']})</td><td style=\"padding: 6px; border: 1px solid #cbd5e1;\">{ptb['dur_str']}</td><td style=\"padding: 6px; border: 1px solid #cbd5e1;\">{ptb['start']}</td><td style=\"padding: 6px; border: 1px solid #cbd5e1;\">{ptb['end']}</td></tr>"

        sd_rows_html = ""
        for stb in timeline_data['sd_table']:
            is_active = "background-color: #d1fae5; font-weight: bold;" if stb['lord'] == timeline_data['sd']['lord'] else ""
            sd_rows_html += f"<tr style=\"{is_active}\"><td style=\"padding: 6px; border: 1px solid #cbd5e1;\">{stb['lord']} ({stb['num']})</td><td style=\"padding: 6px; border: 1px solid #cbd5e1;\">{stb['dur_str']}</td><td style=\"padding: 6px; border: 1px solid #cbd5e1;\">{stb['start']}</td><td style=\"padding: 6px; border: 1px solid #cbd5e1;\">{stb['end']}</td></tr>"

        missing_acts_html = "".join([f"<li style='margin-bottom:10px;'><strong style='color:#b45309;'>Missing {m['n']} - Psychological Trait:</strong> {m['trait']}<br/><strong>Physical Anchor:</strong> {m['rem']}<br/><span style='color:#64748b; font-style:italic;'>Energetic Result: {m['act']}</span></li>" for m in missing_acts]) if missing_acts else "<li><i>No missing nodes to activate.</i></li>"

        dosha_override_html = ""
        if doshas:
            override_list = ""
            if kalsarpa: override_list += "<li>KALSARPA: Align Name Number to 1 or 3. Wear Hessonite. Clear NW Vastu zone.</li>"
            if bandhan: override_list += "<li>BANDHAN (CRITICAL): Chant Mahamrityunjaya. Use Switch Word 'DIVINE ORDER CANCEL CLEAR'. Avoid dark blue entirely.</li>"
            dosha_override_html = f"<div style=\"background-color: #fef2f2; border: 1px solid #fca5a5; padding: 15px; border-radius: 5px; margin-top: 20px;\"><h4 style=\"font-size: 14px; color: #b91c1c; margin: 0 0 10px 0; text-transform: uppercase;\">⚠ MANDATORY DOSHA OVERRIDES</h4><ul style=\"font-size: 14px; margin: 0; padding-left: 20px; color: #991b1b; font-weight: bold;\">{override_list}</ul></div>"

        py_desc = PY_DETAILS.get(py, "Transition Year.")
        if py_karmic in [13, 14, 16, 19]:
            py_desc += f"<br/><strong style='color:#b91c1c;'>{MASTER_KARMIC_PY[py_karmic]}</strong>"
        elif py_master in [11, 22, 33]:
            py_desc += f"<br/><strong style='color:#b45309;'>{MASTER_KARMIC_PY[py_master]}</strong>"

        success_factor = get_success_rate(mulank, py)

        # Build complete dossier using standard concatenation to avoid triple-quote parser errors
        dossier_html = (
            '<div style="background-color: white; color: #0f172a; padding: 40px; font-family: \'Times New Roman\', Times, serif; border-radius: 10px; box-shadow: 0 4px 15px rgba(0,0,0,0.1); max-width: 900px; margin: 0 auto; line-height: 1.6;">\n'
            '<h1 style="text-align: center; color: #1e3a8a; font-size: 36px; font-weight: 900; margin-bottom: 5px; letter-spacing: 2px;">AVE DOSSIER</h1>\n'
            '<h3 style="text-align: center; color: #475569; border-bottom: 2px solid #1e3a8a; padding-bottom: 15px; margin-top: 0; font-size: 16px; text-transform: uppercase; letter-spacing: 1px;">Certified Professional Numerology Analysis</h3>\n'
            f'<div style="text-align: right; font-size: 12px; color: #64748b; margin-top: 10px;">Ref: AVE-{mulank}{bhagyank}-{datetime.now().strftime("%M%S")}<br/>Date: {datetime.now().strftime("%d/%m/%Y")}</div>\n'
            '<h3 style="color: #1e3a8a; font-size: 18px; margin-top: 30px; border-bottom: 1px solid #cbd5e1; padding-bottom: 5px;">I. SUBJECT IDENTIFICATION</h3>\n'
            '<table style="width: 100%; border-collapse: collapse; font-size: 14px; margin-top: 10px;">\n'
            f'<tr><td style="padding: 8px; border: 1px solid #cbd5e1; background-color: #f1f5f9; font-weight: bold; width: 25%;">Full Name</td><td style="padding: 8px; border: 1px solid #cbd5e1; width: 25%; font-weight: bold;">{name}</td><td style="padding: 8px; border: 1px solid #cbd5e1; background-color: #f1f5f9; font-weight: bold; width: 25%;">Origin City</td><td style="padding: 8px; border: 1px solid #cbd5e1; width: 25%;">{city}</td></tr>\n'
            f'<tr><td style="padding: 8px; border: 1px solid #cbd5e1; background-color: #f1f5f9; font-weight: bold;">Date of Birth</td><td style="padding: 8px; border: 1px solid #cbd5e1;">{dob.strftime("%d/%m/%Y")}</td><td style="padding: 8px; border: 1px solid #cbd5e1; background-color: #f1f5f9; font-weight: bold;">Time of Birth</td><td style="padding: 8px; border: 1px solid #cbd5e1;">{tob_input}</td></tr>\n'
            f'<tr><td style="padding: 8px; border: 1px solid #cbd5e1; background-color: #f1f5f9; font-weight: bold;">Mulank</td><td style="padding: 8px; border: 1px solid #cbd5e1; font-weight: bold; color: #1e3a8a;">{mulank} {"<span style=\'color:red; font-size:10px;\'>[KARMIC]</span>" if karmicD else ""}</td><td style="padding: 8px; border: 1px solid #cbd5e1; background-color: #f1f5f9; font-weight: bold;">Bhagyank</td><td style="padding: 8px; border: 1px solid #cbd5e1; font-weight: bold; color: #1e3a8a;">{bhagyank} {"<span style=\'color:#b45309; font-size:10px;\'>[MASTER]</span>" if masterN else ""}</td></tr>\n'
            f'<tr><td style="padding: 8px; border: 1px solid #cbd5e1; background-color: #f1f5f9; font-weight: bold;">Hora Anchor (D2)</td><td style="padding: 8px; border: 1px solid #cbd5e1;">{hora_num}</td><td style="padding: 8px; border: 1px solid #cbd5e1; background-color: #f1f5f9; font-weight: bold;">Navansh Anchor (D9)</td><td style="padding: 8px; border: 1px solid #cbd5e1;">{navansh_num} <br/><span style="font-size:10px; color:#64748b;">(Elapsed: {elapsed_time_str})</span></td></tr>\n'
            f'<tr><td style="padding: 8px; border: 1px solid #cbd5e1; background-color: #f1f5f9; font-weight: bold;">Name Expression</td><td style="padding: 8px; border: 1px solid #cbd5e1; font-weight: bold;">{exp_final} (Total: {exp_total}) {"<span style=\'color:#b45309; font-size:10px;\'>[MASTER]</span>" if exp_red_data["master"] else ""}</td><td style="padding: 8px; border: 1px solid #cbd5e1; background-color: #f1f5f9; font-weight: bold;">Target Date</td><td style="padding: 8px; border: 1px solid #cbd5e1; font-weight: bold;">{target_date.strftime("%d/%m/%Y")}</td></tr>\n'
            '</table>\n'
            '<h3 style="text-align: center; color: #1e3a8a; font-size: 16px; margin-top: 30px;">THE 9-KI NATAL SURYA GRID</h3>\n'
            '<table style="width: 200px; border-collapse: collapse; margin: 15px auto; box-shadow: 0 4px 6px rgba(0,0,0,0.05);">\n'
            f'<tr>{render_grid_cell(6)}{render_grid_cell(1)}{render_grid_cell(8)}</tr>\n'
            f'<tr>{render_grid_cell(7)}{render_grid_cell(5)}{render_grid_cell(3)}</tr>\n'
            f'<tr>{render_grid_cell(2)}{render_grid_cell(9)}{render_grid_cell(4)}</tr>\n'
            '</table>\n'
            f'<div style="text-align: center; font-size: 12px; color: #64748b; margin-bottom: 30px;">(Grid Array: {", ".join(map(str, grid_arr))})</div>\n'
            '<div style="page-break-before: always; margin-top: 40px;"></div>\n'
            '<h3 style="color: #1e3a8a; font-size: 18px; border-bottom: 1px solid #cbd5e1; padding-bottom: 5px;">II. PSYCHOLOGICAL & NUMEROLOGICAL SYNTHESIS</h3>\n'
            f'<div style="background-color: #f8fafc; border-left: 4px solid #1e3a8a; padding: 15px; font-size: 14px; font-style: italic; margin-top: 15px;">{nature_text}</div>\n'
            '<div style="margin-top: 20px; font-size: 14px;">\n'
            f'<p><strong style="color: #1e3a8a;">FOUNDATIONAL PRAKRITI:</strong> Element: {NATURE_MAP[mulank]["element"]} | Direction: {NATURE_MAP[mulank]["dir"]} | Family: {NATURE_MAP[mulank]["family"]}</p>\n'
            f'<p><strong style="color: #1e3a8a;">MULANK TRAITS:</strong> {NATURE_MAP[mulank]["pos"]}</p>\n'
            f'<p><strong style="color: #b91c1c;">MULANK NEGATIVES:</strong> {NATURE_MAP[mulank]["neg"]}</p>\n'
            f'<p><strong style="color: #b91c1c;">MULANK ROOT CONFLICT:</strong> {NATURE_MAP[mulank]["root"]}</p>\n'
            f'<p><strong style="color: #15803d;">DESTINY MANIFESTATION:</strong> {NATURE_MAP[bhagyank]["res"]}</p>\n'
            '</div>\n'
            '<h4 style="font-size: 14px; color: #1e3a8a; margin-bottom: 5px; margin-top: 15px;">[REPETITIVE NODES SIGNIFICANCE]</h4>\n'
            f'<ul style="font-size: 14px; margin-top: 0; padding-left: 20px; color: #334155;">{rep_html}</ul>\n'
            '<h3 style="color: #1e3a8a; font-size: 18px; margin-top: 30px; border-bottom: 1px solid #cbd5e1; padding-bottom: 5px;">III. GRID ARCHITECTURE & PLANE INTEGRATION</h3>\n'
            '<h4 style="font-size: 14px; color: #15803d; margin-bottom: 5px; margin-top: 15px;">[ACTIVATED PLANES - STRENGTHS]</h4>\n'
            f'<ul style="font-size: 14px; margin-top: 0; padding-left: 20px; color: #334155;">{comp_planes_html}</ul>\n'
            '<h4 style="font-size: 14px; color: #b91c1c; margin-bottom: 5px; margin-top: 15px;">[FRACTURED PLANES - 1 MISSING]</h4>\n'
            f'<ul style="font-size: 14px; margin-top: 0; padding-left: 20px; color: #334155;">{part_planes_html}</ul>\n'
            '<h4 style="font-size: 14px; color: #b91c1c; margin-bottom: 5px; margin-top: 15px;">[WEAK PLANES - 2 MISSING]</h4>\n'
            f'<ul style="font-size: 14px; margin-top: 0; padding-left: 20px; color: #334155;">{weak_planes_html}</ul>\n'
            '<h4 style="font-size: 14px; color: #7f1d1d; margin-bottom: 5px; margin-top: 15px;">[EMPTY PLANES - ALL MISSING]</h4>\n'
            f'<ul style="font-size: 14px; margin-top: 0; padding-left: 20px; color: #334155;">{empty_planes_html}</ul>\n'
            '<div style="page-break-before: always; margin-top: 40px;"></div>\n'
            '<h3 style="color: #1e3a8a; font-size: 18px; border-bottom: 1px solid #cbd5e1; padding-bottom: 5px;">IV. YOGAS, DOSHAS & ARCHETYPES</h3>\n'
            '<h4 style="font-size: 14px; color: #15803d; margin-bottom: 5px; margin-top: 15px;">[AUSPICIOUS YOGAS & ARCHETYPES]</h4>\n'
            f'<ul style="font-size: 14px; margin-top: 0; padding-left: 20px; color: #334155;">{combo_yogas_html}</ul>\n'
            '<h4 style="font-size: 14px; color: #b91c1c; margin-bottom: 5px; margin-top: 15px;">[CRITICAL DOSHAS & WARNINGS]</h4>\n'
            f'<ul style="font-size: 14px; margin-top: 0; padding-left: 20px; color: #991b1b; font-weight: bold;">{doshas_html}</ul>\n'
            '<h3 style="color: #1e3a8a; font-size: 18px; margin-top: 30px; border-bottom: 1px solid #cbd5e1; padding-bottom: 5px;">V. VOCATIONAL DESTINY</h3>\n'
            f'<p style="font-size: 14px;"><strong>Base Calling (Mulank):</strong> {NATURE_MAP[mulank]["career"]}</p>\n'
            f'<p style="font-size: 14px;"><strong>Destiny Align (Bhagyank):</strong> {NATURE_MAP[bhagyank]["career"]}</p>\n'
            '<div style="background-color: #fef2f2; border: 1px solid #fca5a5; padding: 15px; border-radius: 5px; margin-top: 15px;">\n'
            '<h4 style="font-size: 14px; color: #b91c1c; margin: 0 0 5px 0; text-transform: uppercase;">⚠ STRICT AVOIDANCE ZONE</h4>\n'
            f'<p style="font-size: 14px; color: #991b1b; margin: 0;">{avoid_career}</p>\n'
            '</div>\n'
            '<h4 style="font-size: 14px; color: #1e3a8a; margin-bottom: 5px; margin-top: 15px;">[SPECIFIC GRID KARAKAS (APTITUDE)]</h4>\n'
            f'<ul style="font-size: 14px; margin-top: 0; padding-left: 20px; color: #334155;">{vocs_html}</ul>\n'
            '<div style="page-break-before: always; margin-top: 40px;"></div>\n'
            '<h3 style="color: #1e3a8a; font-size: 18px; border-bottom: 1px solid #cbd5e1; padding-bottom: 5px;">VI. TEMPORAL FORECASTING (45-YEAR CYCLE)</h3>\n'
            '<div style="background-color: #f8fafc; border: 1px solid #cbd5e1; padding: 15px; border-radius: 5px; margin-top: 15px; font-size: 14px;">\n'
            f'<p style="margin-top:0;">You are currently operating under the intense influence of the <strong>{cMD["lord"]} Mahadasha ({cMD["num"]})</strong>.<br/>\n'
            f'<span style="color: #1e3a8a; font-weight: bold;">{timeline_data["md_start"]} to {timeline_data["md_end"]}</span><br/>{cMD["traits"]}</p>\n'
            f'<p>The sub-period (Antardasha) is ruled by <strong>{cAD["lord"]} ({cAD["num"]})</strong>.<br/>\n'
            f'<span style="color: #1e3a8a; font-weight: bold;">{timeline_data["ad_start"]} to {timeline_data["ad_end"]}</span><br/><em>Phase Analysis:</em> {md_ad_desc}</p>\n'
            '<div style="background-color: #e0e7ff; padding: 10px; border-radius: 5px; margin-top: 10px;">\n'
            f'<p style="margin: 0;"><strong>Personal Year (PY):</strong> {py} <br/> <em>{py_desc}</em></p>\n'
            f'<p style="margin: 5px 0 0 0;"><strong>Base Success Probability for PY {py}:</strong> <span style="color:#b91c1c; font-weight:bold;">{success_factor}</span></p>\n'
            '</div>\n'
            '<div style="background-color: #f1f5f9; padding: 10px; border-radius: 5px; margin-top: 10px;">\n'
            f'<p style="margin: 0 0 5px 0;"><strong>Personal Month (PM):</strong> {pm} <br/> <em>{PM_DETAILS.get(pm, "")}</em></p>\n'
            f'<p style="margin: 0;"><strong>Personal Day (PD):</strong> {pd} <br/> <em>{PD_DETAILS.get(pd, "")}</em></p>\n'
            '</div>\n'
            '</div>\n'
            f'<h4 style="font-size: 14px; color: #1e3a8a; margin-bottom: 10px; margin-top: 20px;">[EXACT ANTARDASHA SUB-DIVISIONS FOR {cMD["lord"].upper()} MAHADASHA]</h4>\n'
            '<table style="width: 100%; border-collapse: collapse; font-size: 13px;">\n'
            '<tr><th style="padding: 6px; border: 1px solid #cbd5e1; background-color: #f1f5f9; text-align: left;">AD Lord</th><th style="padding: 6px; border: 1px solid #cbd5e1; background-color: #f1f5f9; text-align: center;">Yrs</th><th style="padding: 6px; border: 1px solid #cbd5e1; background-color: #f1f5f9; text-align: center;">Mth</th><th style="padding: 6px; border: 1px solid #cbd5e1; background-color: #f1f5f9; text-align: center;">Days</th><th style="padding: 6px; border: 1px solid #cbd5e1; background-color: #f1f5f9; text-align: left;">Start Date</th><th style="padding: 6px; border: 1px solid #cbd5e1; background-color: #f1f5f9; text-align: left;">End Date</th></tr>\n'
            f'{ad_rows_html}</table>\n'
            '<div style="page-break-before: always; margin-top: 40px;"></div>\n'
            '<h3 style="color: #1e3a8a; font-size: 18px; border-bottom: 1px solid #cbd5e1; padding-bottom: 5px;">VII. MICRO-TIMELINES (PRATYANDASHA & SOOKSHMADASHA)</h3>\n'
            f'<h4 style="font-size: 14px; color: #1e3a8a; margin-bottom: 10px; margin-top: 20px;">[PRATYANDASHA (PD) FOR {cAD["lord"].upper()} ANTARDASHA]</h4>\n'
            '<table style="width: 100%; border-collapse: collapse; font-size: 13px;">\n'
            '<tr><th style="padding: 6px; border: 1px solid #cbd5e1; background-color: #f1f5f9; text-align: left;">PD Lord</th><th style="padding: 6px; border: 1px solid #cbd5e1; background-color: #f1f5f9; text-align: left;">Duration</th><th style="padding: 6px; border: 1px solid #cbd5e1; background-color: #f1f5f9; text-align: left;">Start Date</th><th style="padding: 6px; border: 1px solid #cbd5e1; background-color: #f1f5f9; text-align: left;">End Date</th></tr>\n'
            f'{pd_rows_html}</table>\n'
            f'<h4 style="font-size: 14px; color: #1e3a8a; margin-bottom: 10px; margin-top: 20px;">[SOOKSHMADASHA (SD) FOR {timeline_data["pd"]["lord"].upper()} PRATYANDASHA]</h4>\n'
            '<table style="width: 100%; border-collapse: collapse; font-size: 13px;">\n'
            '<tr><th style="padding: 6px; border: 1px solid #cbd5e1; background-color: #f1f5f9; text-align: left;">SD Lord</th><th style="padding: 6px; border: 1px solid #cbd5e1; background-color: #f1f5f9; text-align: left;">Duration</th><th style="padding: 6px; border: 1px solid #cbd5e1; background-color: #f1f5f9; text-align: left;">Start Date</th><th style="padding: 6px; border: 1px solid #cbd5e1; background-color: #f1f5f9; text-align: left;">End Date</th></tr>\n'
            f'{sd_rows_html}</table>\n'
            '<div style="page-break-before: always; margin-top: 40px;"></div>\n'
            '<h3 style="color: #1e3a8a; font-size: 18px; border-bottom: 1px solid #cbd5e1; padding-bottom: 5px;">VIII. HOLISTIC PRESCRIPTION & NODE ACTIVATION</h3>\n'
            f'<p style="font-size: 14px;"><strong>[CRYSTAL BLUEPRINT]:</strong> {", ".join(crys)}</p>\n'
            '<h4 style="font-size: 14px; color: #b45309; margin-bottom: 5px; margin-top: 15px;">[MISSING NODE PSYCHOLOGY & ACTIVATIONS]</h4>\n'
            f'<ul style="font-size: 14px; margin-top: 0; padding-left: 20px; color: #334155;">{missing_acts_html}</ul>\n'
            '<h4 style="font-size: 14px; color: #15803d; margin-bottom: 5px; margin-top: 15px;">[CORE LIFESTYLE RITUALS]</h4>\n'
            f'<ul style="font-size: 14px; margin-top: 0; padding-left: 20px; color: #334155;"><li>{UPLIFT_DATA.get(mulank, "")}</li><li>{UPLIFT_DATA.get(bhagyank, "")}</li><li><strong>Karmic Seva:</strong> {SEVA_DATA.get(mulank, "")}</li></ul>\n'
            '<h4 style="font-size: 14px; color: #6b21a8; margin-bottom: 5px; margin-top: 15px;">[MANTRA & VASTU SADHANA]</h4>\n'
            '<table style="width: 100%; border-collapse: collapse; font-size: 14px;">\n'
            f'<tr><td style="padding: 6px; border: 1px solid #cbd5e1; width: 150px; font-weight: bold; background-color: #f1f5f9;">Yantra</td><td style="padding: 6px; border: 1px solid #cbd5e1;">{db_rem["yantra"]}</td></tr>\n'
            f'<tr><td style="padding: 6px; border: 1px solid #cbd5e1; font-weight: bold; background-color: #f1f5f9;">Mantra</td><td style="padding: 6px; border: 1px solid #cbd5e1; font-weight: bold; color: #6b21a8;">{db_rem["mantra"]}</td></tr>\n'
            f'<tr><td style="padding: 6px; border: 1px solid #cbd5e1; font-weight: bold; background-color: #f1f5f9;">Vastu</td><td style="padding: 6px; border: 1px solid #cbd5e1;">{db_rem["vastu"]}</td></tr>\n'
            f'<tr><td style="padding: 6px; border: 1px solid #cbd5e1; font-weight: bold; background-color: #f1f5f9;">Herbs</td><td style="padding: 6px; border: 1px solid #cbd5e1;">{db_rem["herbs"]}</td></tr>\n'
            '</table>\n'
            f'{dosha_override_html}\n'
            '<div style="text-align: center; font-size: 10px; color: #94a3b8; margin-top: 50px; border-top: 1px solid #e2e8f0; padding-top: 10px;">END OF DOSSIER - (c) ARISTO VOYAGES ENGINE</div>\n'
            '</div>\n'
        )

        # ==========================================
        # RENDER UI TABS
        # ==========================================
        
        col_grid, col_stats = st.columns([1, 4])
        with col_grid:
            st.markdown("### 9-Ki Natal Grid")
            layout = [6, 1, 8, 7, 5, 3, 2, 9, 4]
            grid_html_disp = '<div style="display: grid; grid-template-columns: repeat(3, 1fr); gap: 5px; width: 100%; max-width: 200px; margin: 0 auto;">'
            for num in layout:
                cnt = freq.get(num, 0)
                bg = '#4f46e5' if cnt > 0 else '#1e293b'
                color = 'white' if cnt > 0 else '#475569'
                txt = str(num) if cnt > 0 else ''
                count_badge = f'<span style="position:absolute; top:2px; right:4px; font-size:10px; color:rgba(255,255,255,0.7);">x{cnt}</span>' if cnt > 1 else ''
                grid_html_disp += f'<div style="background: {bg}; color: {color}; height: 55px; display: flex; align-items: center; justify-content: center; border-radius: 8px; font-weight: 900; position: relative; font-size: 1.4rem; box-shadow: inset 0 0 10px rgba(0,0,0,0.5);">{txt}{count_badge}</div>'
            grid_html_disp += '</div>'
            st.markdown(grid_html_disp, unsafe_allow_html=True)
            st.markdown(f"<h2 style='margin-top: 15px; color: #6366f1; text-align: center;'>{mulank} / {bhagyank}</h2><p style='font-size: 12px; color: gray; margin-top:-15px; text-align: center;'>Mulank / Bhagyank</p>", unsafe_allow_html=True)

        with col_stats:
            st.markdown("### Profile Summary")
            st.markdown(f"**Name:** {name} | **DOB:** {dob.strftime('%d/%m/%Y')} | **TOB:** {tob_input} | **Origin:** {city}")
            st.markdown(f"**Hora Anchor (D2):** {hora_num} | **Navansh Anchor (D9):** {navansh_num} *(Elapsed in Hora: {elapsed_time_str})*")
            st.markdown(f"**System Status:** {astro['label']}")

        t1, t2, t3, t4, t5, t6, t7, t8, t9 = st.tabs(["Overview", "Name Analysis", "Grid & Planes", "Yogas & Doshas", "Career", "Timeline", "Micro Timelines", "Remedies", "Case Report"])

        with t1:
            st.subheader("Psychological Synthesis")
            st.write(nature_text)
            
            c1, c2 = st.columns(2)
            with c1:
                st.markdown(f"#### Mulank Root Conflict ({mulank})")
                st.info(f"{NATURE_MAP[mulank]['d']}")
                st.error(f"**Root Challenge:** {NATURE_MAP[mulank]['root']}")
            with c2:
                st.markdown(f"#### Bhagyank Destiny Manifestation ({bhagyank})")
                st.info(f"{NATURE_MAP[bhagyank]['d']}")
                st.success(f"**Ultimate Result:** {NATURE_MAP[bhagyank]['res']}")

            st.markdown("#### Core Personality Blueprint")
            st.warning(f"*{NATURE_MAP[mulank]['char']}*")

            st.markdown("#### Foundational Prakriti & Environment")
            st.info(f"**Element:** {NATURE_MAP[mulank]['element']} | **Direction:** {NATURE_MAP[mulank]['dir']} | **Family Role:** {NATURE_MAP[mulank]['family']}")

            c3, c4 = st.columns(2)
            with c3:
                st.markdown("**Positive Traits:**")
                st.success(NATURE_MAP[mulank]['pos'])
            with c4:
                st.markdown("**Negative Traits:**")
                st.error(NATURE_MAP[mulank]['neg'])

        with t2:
            st.subheader("Chaldean Expression Engine")
            
            st.markdown("#### Name Calculation Breakdown")
            breakdown_html = '<div style="display: flex; flex-wrap: wrap; gap: 8px; justify-content: center; margin-bottom: 30px;">'
            for item in name_breakdown:
                if item.get('space'):
                    breakdown_html += '<div style="width: 20px;"></div>'
                    continue
                bg_color = 'rgba(147, 51, 234, 0.2)' if item['vowel'] else 'rgba(16, 185, 129, 0.2)' 
                border_color = 'rgba(147, 51, 234, 0.5)' if item['vowel'] else 'rgba(16, 185, 129, 0.5)'
                text_color = '#d8b4fe' if item['vowel'] else '#6ee7b7'
                breakdown_html += (
                    f'<div style="display: flex; flex-direction: column; align-items: center; background: {bg_color}; border: 1px solid {border_color}; border-radius: 8px; padding: 10px; min-width: 45px;">'
                    f'<span style="font-size: 20px; font-weight: 900; color: white;">{item["char"]}</span>'
                    f'<span style="font-size: 14px; font-weight: bold; color: {text_color};">{item["val"]}</span>'
                    f'</div>'
                )
            breakdown_html += '</div>'
            st.markdown(breakdown_html, unsafe_allow_html=True)
            
            st.markdown("<hr style='border-color: #334155; margin-bottom: 30px;'/>", unsafe_allow_html=True)
            
            st.markdown(f"<h1 style='text-align: center; color: #6366f1; font-size: 6rem; margin:0; line-height: 1;'>{exp_final}</h1>", unsafe_allow_html=True)
            st.markdown(f"<h3 style='text-align: center; color: #94a3b8; margin-top: 5px;'>Total Sum: {exp_total}</h3>", unsafe_allow_html=True)
            
            if exp_red_data['master']:
                st.markdown(f"<h4 style='text-align: center; color: #fbbf24; margin-top:-10px;'>[MASTER NUMBER RETAINED]</h4>", unsafe_allow_html=True)
                
            st.markdown("<p style='text-align: center; color: gray; margin-top: 10px;'>The vibration of your name dictates how your internal Mulank manifests in society. It acts as the final lens through which the world views your grid.</p>", unsafe_allow_html=True)
            
            c1, c2 = st.columns(2)
            
            h_text = f"<div style='background: #1e293b; padding: 20px; border-radius: 15px; text-align: center;'><b>Soul Urge (Heart/Vowels)</b><br><span style='font-size: 2.5rem; font-weight: 900; color: #a855f7;'>{heart_final}</span><br><span style='color: #94a3b8; font-size: 0.9rem;'>Total Sum: {heart_total}</span>"
            if heart_red_data['master']: h_text += f"<br><span style='color: #fbbf24; font-size: 0.8rem; font-weight: bold;'>[MASTER NUMBER]</span>"
            h_text += "</div>"
            c1.markdown(h_text, unsafe_allow_html=True)
            
            p_text = f"<div style='background: #1e293b; padding: 20px; border-radius: 15px; text-align: center;'><b>Personality (Consonants)</b><br><span style='font-size: 2.5rem; font-weight: 900; color: #22c55e;'>{pers_final}</span><br><span style='color: #94a3b8; font-size: 0.9rem;'>Total Sum: {pers_total}</span>"
            if pers_red_data['master']: p_text += f"<br><span style='color: #fbbf24; font-size: 0.8rem; font-weight: bold;'>[MASTER NUMBER]</span>"
            p_text += "</div>"
            c2.markdown(p_text, unsafe_allow_html=True)

        with t3:
            st.subheader("Grid Architecture & Plane Integration")
            st.markdown("This section analyzes the structural integrity of your psyche. Complete planes offer massive lifelong advantages, while fractured planes reveal the exact energetic void causing your failures.")
            
            if comp_planes:
                st.markdown("#### ✅ Activated Planes (Strengths)")
                for p in comp_planes:
                    st.markdown(f"""
                    <div style="background: rgba(20, 83, 45, 0.2); border: 1px solid rgba(34, 197, 94, 0.3); padding: 15px; border-radius: 10px; margin-bottom: 10px;">
                        <strong style="color: #86efac; font-size: 16px;">{p['t']}</strong><br/>
                        <p style="color: #dcfce3; margin-top: 5px; font-size: 14px;">{p['d']}</p>
                    </div>
                    """, unsafe_allow_html=True)
            else:
                st.warning("No complete planes generated in the core matrix.")

            if part_planes:
                st.markdown("#### ❌ Fractured Planes (1 Node Missing)")
                for p in part_planes:
                    st.markdown(f"""
                    <div style="background: rgba(127, 29, 29, 0.1); border: 1px solid rgba(239, 68, 68, 0.3); padding: 15px; border-radius: 10px; margin-bottom: 10px;">
                        <strong style="color: #fca5a5; font-size: 16px;">{p['t']} (Missing Node: {p['m']})</strong><br/>
                        <span style="font-size: 12px; color: #cbd5e1;">Present Nodes: {p['p']}</span><br/>
                        <p style="color: #f87171; margin-top: 5px; font-size: 14px;"><b>The Repercussion:</b> {p['d']}</p>
                    </div>
                    """, unsafe_allow_html=True)
                    
            if weak_planes:
                st.markdown("#### ⚠️ Weak Planes (2 Nodes Missing)")
                for p in weak_planes:
                    st.markdown(f"""
                    <div style="background: rgba(180, 83, 9, 0.1); border: 1px solid rgba(245, 158, 11, 0.3); padding: 15px; border-radius: 10px; margin-bottom: 10px;">
                        <strong style="color: #fcd34d; font-size: 16px;">{p['t']} (Missing Nodes: {p['m']})</strong><br/>
                        <span style="font-size: 12px; color: #cbd5e1;">Only Present Node: {p['p']}</span><br/>
                        <p style="color: #fbbf24; margin-top: 5px; font-size: 14px;"><b>The Repercussion:</b> {p['d']}</p>
                    </div>
                    """, unsafe_allow_html=True)

            if empty_planes:
                st.markdown("#### ☠️ Empty Planes (No Nodes Present)")
                for p in empty_planes:
                    st.error(f"**{p['t']}:** {p['d']}")
                    
            if rep_traits:
                st.markdown("#### 🔄 Repetitive Nodes Significance")
                for r in rep_traits:
                    st.info(f"**Number {r['n']} (Appears {r['count']} times):** {r['desc']}")

        with t4:
            st.subheader("Auspicious Yogas & Malefic Doshas")
            c1, c2 = st.columns(2)
            with c1:
                st.markdown("#### Divine Yogas & Archetypes")
                if yogas:
                    for y in yogas: st.success(f"**{y['t']}**: {y['d']}")
                if archetypes:
                    for arch in archetypes: st.success(f"**Archetype: {arch['t']}**\n\n{arch['d']}")
                if not yogas and not archetypes:
                    st.info("No specific dynamic yogas or archetypes triggered.")
                    
            with c2:
                st.markdown("#### Critical Doshas (Severe Warnings)")
                if doshas:
                    for d in doshas: st.error(f"**{d['t']}**: {d['d']}")
                else:
                    st.success("No severe malefic doshas detected in the core matrix.")

        with t5:
            st.subheader("Vocational Routing & Restrictions")
            c1, c2 = st.columns(2)
            with c1:
                st.info(f"**Base Calling (Mulank):** {NATURE_MAP[mulank]['career']}")
                st.success(f"**Destiny Alignment (Bhagyank):** {NATURE_MAP[bhagyank]['career']}")
            with c2:
                st.error(f"**STRICT AVOIDANCE ZONE:** {avoid_career}")

            st.markdown("#### Specific Grid Karakas (Aptitude Matrix)")
            if vocs:
                for v in vocs: st.info(f"**{v['t']}**: {v['d']}")
            else:
                st.warning("Universal adaptability suggested. No highly restrictive professional Karakas detected. You can succeed in multiple generalized fields.")

        with t6:
            st.subheader(f"Temporal Forecasting (Active Target: {target_date.strftime('%d/%m/%Y')})")
            st.markdown("You are currently operating under the intense influence of the **Mahadasha** listed below. This period heavily flavors all your endeavors, requiring you to align your goals with its energy to minimize karmic friction.")
            
            c1, c2 = st.columns(2)
            c1.markdown(f"""
            <div style='background: rgba(99, 102, 241, 0.1); padding: 20px; border-radius: 15px; border: 1px solid #6366f1;'>
                <h4 style='color:#818cf8; margin-top:0;'>Major Period (Mahadasha)</h4>
                <h2 style='font-size:3rem; margin:0;'>{cMD['lord']} ({cMD['num']})</h2>
                <span style='color: #a5b4fc; font-weight: bold; display: block; margin-bottom: 10px;'>{timeline_data['md_start']} to {timeline_data['md_end']}</span>
                <p>{cMD['traits']}</p>
            </div>
            """, unsafe_allow_html=True)
            
            c2.markdown(f"""
            <div style='background: rgba(168, 85, 247, 0.1); padding: 20px; border-radius: 15px; border: 1px solid #a855f7;'>
                <h4 style='color:#c084fc; margin-top:0;'>Sub Period (Antardasha)</h4>
                <h2 style='font-size:3rem; margin:0;'>{cAD['lord']} ({cAD['num']})</h2>
                <span style='color: #d8b4fe; font-weight: bold; display: block; margin-bottom: 10px;'>{timeline_data['ad_start']} to {timeline_data['ad_end']}</span>
                <p style='color:#e9d5ff;'>{md_ad_desc}</p>
            </div>
            """, unsafe_allow_html=True)

            st.markdown(f"#### Micro-Timeline Calculation")
            cols = st.columns(3)
            
            py_ui_text = f"**Personal Year:** {py}\n\n*{py_desc.replace('<br/>', ' ')}*"
            cols[0].info(py_ui_text)
            cols[1].info(f"**Personal Month:** {pm}\n\n*{PM_DETAILS.get(pm, '')}*")
            cols[2].info(f"**Personal Day:** {pd}\n\n*{PD_DETAILS.get(pd, '')}*")
            
            st.markdown(f"**Base Success Probability for PY {py}:** {success_factor}")
            
            st.markdown(f"#### Complete Antardasha Sub-Divisions for {cMD['lord']} Mahadasha")
            st.markdown("This table calculates the exact Years, Months, and Days added sequentially per astrological matrix rules.")
            
            ad_table_html_disp = (
                '<table style="width:100%; border-collapse: collapse; margin-top: 10px;">\n'
                '<tr style="background-color: #1e293b; border-bottom: 1px solid #475569;">\n'
                '<th style="padding: 8px; text-align: left;">AD Lord</th>\n'
                '<th style="padding: 8px; text-align: left;">Years</th>\n'
                '<th style="padding: 8px; text-align: left;">Months</th>\n'
                '<th style="padding: 8px; text-align: left;">Days</th>\n'
                '<th style="padding: 8px; text-align: left;">Start Date</th>\n'
                '<th style="padding: 8px; text-align: left;">End Date</th>\n'
                '</tr>\n'
            )
            for row in timeline_data["ad_table"]:
                bg_color = "rgba(168, 85, 247, 0.2)" if row['lord'] == cAD['lord'] else "transparent"
                ad_table_html_disp += (
                    f'<tr style="background-color: {bg_color}; border-bottom: 1px solid #334155;">\n'
                    f'<td style="padding: 8px;">{row["lord"]} ({row["num"]})</td>\n'
                    f'<td style="padding: 8px;">{row["y"]}</td>\n'
                    f'<td style="padding: 8px;">{row["m"]}</td>\n'
                    f'<td style="padding: 8px;">{row["d"]}</td>\n'
                    f'<td style="padding: 8px;">{row["start"]}</td>\n'
                    f'<td style="padding: 8px;">{row["end"]}</td>\n'
                    '</tr>\n'
                )
            ad_table_html_disp += '</table>'
            st.markdown(ad_table_html_disp, unsafe_allow_html=True)

        with t7:
            st.subheader(f"Micro-Dasha Forecasting (Active Target: {target_date.strftime('%d/%m/%Y')})")
            st.markdown("This section breaks down the currently active Antardasha into its precise **Pratyandasha (PD)** and **Sookshmadasha (SD)** fractions.")

            c1, c2 = st.columns(2)
            c1.markdown(f"""
            <div style='background: rgba(168, 85, 247, 0.1); padding: 20px; border-radius: 15px; border: 1px solid #a855f7;'>
                <h4 style='color:#c084fc; margin-top:0;'>Current Antardasha (AD)</h4>
                <h2 style='font-size:2rem; margin:0;'>{cAD['lord']} ({cAD['num']})</h2>
                <span style='color: #d8b4fe; font-weight: bold; display: block; margin-bottom: 10px;'>{timeline_data['ad_start']} to {timeline_data['ad_end']}</span>
            </div>
            """, unsafe_allow_html=True)
            
            c2.markdown(f"""
            <div style='background: rgba(56, 189, 248, 0.1); padding: 20px; border-radius: 15px; border: 1px solid #38bdf8;'>
                <h4 style='color:#7dd3fc; margin-top:0;'>Current Pratyandasha (PD)</h4>
                <h2 style='font-size:2rem; margin:0;'>{timeline_data['pd']['lord']} ({timeline_data['pd']['num']})</h2>
                <span style='color: #bae6fd; font-weight: bold; display: block; margin-bottom: 10px;'>{timeline_data['pd_start']} to {timeline_data['pd_end']}</span>
            </div>
            """, unsafe_allow_html=True)

            st.markdown(f"#### Complete Pratyandasha (PD) Cycle for {cAD['lord']} AD")
            st.markdown(f"Calculated by allocating {cAD['lord']}'s total AD duration proportionally across all 9 planets.")
            pd_table_html_disp = (
                '<table style="width:100%; border-collapse: collapse; margin-top: 10px; margin-bottom: 20px;">\n'
                '<tr style="background-color: #1e293b; border-bottom: 1px solid #475569;">\n'
                '<th style="padding: 8px; text-align: left;">PD Lord</th>\n'
                '<th style="padding: 8px; text-align: left;">Duration</th>\n'
                '<th style="padding: 8px; text-align: left;">Start Date</th>\n'
                '<th style="padding: 8px; text-align: left;">End Date</th>\n'
                '</tr>\n'
            )
            for row in timeline_data["pd_table"]:
                bg_color = "rgba(56, 189, 248, 0.2)" if row['lord'] == timeline_data['pd']['lord'] else "transparent"
                pd_table_html_disp += (
                    f'<tr style="background-color: {bg_color}; border-bottom: 1px solid #334155;">\n'
                    f'<td style="padding: 8px; font-weight: bold;">{row["lord"]} ({row["num"]})</td>\n'
                    f'<td style="padding: 8px;">{row["dur_str"]}</td>\n'
                    f'<td style="padding: 8px;">{row["start"]}</td>\n'
                    f'<td style="padding: 8px;">{row["end"]}</td>\n'
                    '</tr>\n'
                )
            pd_table_html_disp += '</table>'
            st.markdown(pd_table_html_disp, unsafe_allow_html=True)

            st.markdown(f"#### Complete Sookshmadasha (SD) Cycle for {timeline_data['pd']['lord']} PD")
            st.markdown(f"Calculated by allocating {timeline_data['pd']['lord']}'s total PD duration proportionally across all 9 planets.")
            sd_table_html_disp = (
                '<table style="width:100%; border-collapse: collapse; margin-top: 10px;">\n'
                '<tr style="background-color: #1e293b; border-bottom: 1px solid #475569;">\n'
                '<th style="padding: 8px; text-align: left;">SD Lord</th>\n'
                '<th style="padding: 8px; text-align: left;">Duration</th>\n'
                '<th style="padding: 8px; text-align: left;">Start Date</th>\n'
                '<th style="padding: 8px; text-align: left;">End Date</th>\n'
                '</tr>\n'
            )
            for row in timeline_data["sd_table"]:
                bg_color = "rgba(16, 185, 129, 0.2)" if row['lord'] == timeline_data['sd']['lord'] else "transparent"
                sd_table_html_disp += (
                    f'<tr style="background-color: {bg_color}; border-bottom: 1px solid #334155;">\n'
                    f'<td style="padding: 8px; font-weight: bold;">{row["lord"]} ({row["num"]})</td>\n'
                    f'<td style="padding: 8px;">{row["dur_str"]}</td>\n'
                    f'<td style="padding: 8px;">{row["start"]}</td>\n'
                    f'<td style="padding: 8px;">{row["end"]}</td>\n'
                    '</tr>\n'
                )
            sd_table_html_disp += '</table>'
            st.markdown(sd_table_html_disp, unsafe_allow_html=True)

        with t8:
            st.subheader("Holistic Prescription & Node Activation")
            
            if missing_acts:
                st.markdown("#### ⚡ Artificial Activation of Missing Grid Nodes")
                st.markdown("Because your grid lacks these numbers, you must artificially inject their frequencies into your aura using the following strict physical and energetic anchors:")
                for m in missing_acts:
                    st.warning(f"**Missing Node {m['n']}** \n**Psychological Void:** {m['trait']} \n\n**Physical Anchor:** {m['rem']}  \n**Energetic Result:** {m['act']}")

            st.markdown("#### 💎 Crystal Blueprint")
            st.info(" • ".join(crys))

            c1, c2 = st.columns(2)
            with c1:
                st.markdown("#### 🧘 Core Vibrational Rituals")
                st.success(f"**Uplift (Mulank):** {UPLIFT_DATA.get(mulank, '')}  \n\n**Uplift (Bhagyank):** {UPLIFT_DATA.get(bhagyank, '')}  \n\n**Karmic Seva:** {SEVA_DATA.get(mulank, '')}")
            
            with c2:
                st.markdown("#### 🛕 Mantra & Vastu Sadhana")
                st.info(f"**Yantra:** {db_rem['yantra']}  \n\n**Mantra:** {db_rem['mantra']}  \n\n**Vastu:** {db_rem['vastu']}  \n\n**Aromas/Herbs:** {db_rem['herbs']}")

            if doshas:
                st.markdown("#### 🚨 CRITICAL DOSHA OVERRIDES")
                for d in doshas:
                    st.error(d['d'])
                if kalsarpa: st.error("KALSARPA PROTOCOL: Align Name Number to 1 or 3. Wear Hessonite. Clear NW Vastu zone.")
                if bandhan: st.error("BANDHAN PROTOCOL: Chant Mahamrityunjaya. Use Switch Word 'DIVINE ORDER CANCEL CLEAR'. Avoid dark blue colors entirely.")

        with t9:
            st.subheader("Professional Case Report Dossier")
            st.markdown("This tab generates a formalized, printable white-paper report containing all deep psychological and numerological assessments.")
            
            col1, col2 = st.columns([1, 4])
            with col1:
                st.download_button(
                    label="📥 Download HTML Report",
                    data=dossier_html,
                    file_name=f"AVE_Report_{name.replace(' ', '_')}.html",
                    mime="text/html"
                )
            with col2:
                st.markdown("<p style='font-size:12px; color:gray;'>Download this HTML file, open it in any web browser, and press <b>Ctrl+P</b> (or Cmd+P) to print or save it as a perfectly formatted PDF document.</p>", unsafe_allow_html=True)
            
            st.markdown("<hr/>", unsafe_allow_html=True)
            st.markdown(dossier_html, unsafe_allow_html=True)