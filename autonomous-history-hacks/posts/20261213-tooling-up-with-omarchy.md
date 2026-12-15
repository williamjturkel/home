# Tooling Up with Omarchy

_December 13, 2026_  
_Labels: AI, Linux, Omarchy, Workflow_

<!-- ahh:summary Repurposing a 2013 ThinkPad X1 Carbon with Omarchy Linux gives me a fast, keyboard-driven command line where AI agents handle sysadmin chores, navigate Google Cloud, and keep the whole setup recoverable in about a minute. -->

I have been using Unix (and later Linux) systems off and on since the late 1980s. I always loved the keyboard-oriented, command-line workflow, where small tools compose cleanly and your hands rarely have to leave the home row. I will be honest, though: I've never liked sysadmin tasks. I just don't find it rewarding to spend half an afternoon hunting down a broken dependency, a misbehaving daemon, or a cryptic configuration file.

When I started seeing discussions about [Omarchy](https://omarchy.org/), a Linux setup with integrated AI agents (is it a distro? opinions vary), I decided to give it a try. Rather than mess with my main desktop, I dug out a 2013 Lenovo ThinkPad X1 Carbon that had been sitting untouched for about a decade and installed Omarchy on it. To my surprise, it worked right away. Within a few hours I had the feeling that I was working with the computer of the future. The only hardware issue was the thirteen-year-old battery, and replacing that went smoothly. If you have an old laptop gathering dust in a closet, it is well worth checking whether it can run this setup and playing around for a weekend.

Going forward I will not spend much time here writing about how I tweak or fix Omarchy unless a detail matters for the historical work at hand. Still, two advantages are worth calling out right away, because they shape everything else I am building.

First, I get the untrammeled joy of working at the command line while handing off the sysadmin work I have always disliked to an AI agent. Need a package installed, a shell function, a keybinding adjusted, or a stubborn permissions error untangled? Instead of opening twelve browser tabs and piecing together ten-year-old forum threads, I describe what I want and let the agent sort out the plumbing (while I approve the changes).

Second, I had the agent install Google's [Agent Skills](https://github.com/google/skills) repository in lightweight router-only mode (`finding-google-skills`), so instead of stuffing two hundred product guides into every session, the agent fetches only the relevant skill on demand. That let Gemini navigate the maze that is the Google Cloud Console for me: checking my existing projects, enabling the Google Drive API via `gcloud`, and walking me straight to the exact four screens needed to mint my own OAuth `client_id` without getting lost in menus. Having an agent that actually knows its way around Google's current ecosystem makes setting up and managing services far less painful than it used to be.

Working on a 2013 laptop also raises an obvious question: what happens when it finally dies? Back in 2011 I wrote a post called ["Start with a Backup and Versioning Strategy,"](https://williamjturkel.net/williamjturkel/posts/20110222-backup-and-versioning.html) where backup meant Time Machine, nightly bootable external drives, folders of installer images, and offsite cloud storage in case Godzilla stepped on the house while we were both out for a walk. On this ThinkPad I took a simpler route: I treat the local filesystem as disposable.

A shared global instructions file tells every AI agent on the machine to treat Google Drive as the source of truth. Inputs are copied locally from a read-only `rclone` remote, all processing happens on local copies, and durable outputs are copied back non-destructively to a separate read-write remote (`rclone copy`, never destructive syncs). Meanwhile, my shell configuration, keybindings, custom agent skills, and exact package list live in a private dotfiles repository on GitHub with an idempotent bootstrap script. If the X1 Carbon gives up the ghost tomorrow, I can clone that repository onto a replacement machine, run one script, and be back to the exact same working environment in about a minute.

Peace of mind is a nice side effect, of course, but the real payoff is freedom to experiment. When your whole workbench can be rebuilt in sixty seconds, you stop worrying about breaking it.

<!-- ahh:nav:start -->
---

Previous: [Working with AIs That Search, Spider and Scrape](20261212-working-with-ais-that-search-spider-and-scrape.md)  
Next: [The Art of Detection](20261214-the-art-of-detection.md)  
[Back to Autonomous History Hacks](../README.md) &middot; [Subscribe by email](../README.md#subscribe) &middot; [RSS feed](../feed.xml)
<!-- ahh:nav:end -->
