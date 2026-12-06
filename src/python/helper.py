import asyncio
import subprocess
import mp3_tag_editor
import os
import urllib.request
import json
import random
import datetime
import cv2
import random
import supportedsites

from PIL import Image
from aiogram import Bot
from aiogram.types import Message, FSInputFile
from aiogram.utils.chat_action import ChatActionSender

from config.config import BOT_SETINGS
from config.config import TOKEN

'''
    python3 -m venv .venv &&
    source .venv/bin/activate && 

    pip install --upgrade pip

'''


# TODO 
    # https://subzeroid.github.io/instagrapi/usage-guide/media.html

    # PO Token 
    # python3 -m pip install -U bgutil-ytdlp-pot-provider

# easter egg
cat = ['котик', 'кися', 'котейка', 'кот', 'рыжик', 'рыжня', 'котэ', 'кисан', 'кисан кисан', 'кс кс', 'мяу', 'cat', 'pusy']

# flag for deleting files after sending to bot
del_file = True

# fix for .venv py
curren_path = os.path.dirname(__file__)+'/'
    
async def save_json(a, j): #this method save json info
    folder = curren_path+'JSON_INFO_MP3'
    if not os.path.exists(folder):
        os.makedirs(folder)
    try: # a: name of ID / j: json str
        with open(f"{curren_path}JSON_INFO_MP3/{a}.json", "w") as json_file:
            # SAVE JSON FILE TO HAVE INFO ABOUT SOUND
            json_file.write(json.dumps(j))
            print('[bot][+][JSON SAVE]')
            return True
    except Exception as e:
        print("[bot][-][ERROR JSON SAVE]", e)

# commands for download video
commands_video = ['-video', 'video', '-v', 'видео', '-в', '-видео', 'v', 'в']
commands_audio = ['-audio', 'audio', '-a', 'аудио', '-а', '-аудио', 'a', 'а']
commands_del_msg = ['-del', 'del', '-d', 'd', 'уд', '-уд', 'у', '-у', '-д', 'д']
commands_video_quality = ['best', 'b', 'bestvideo', 'bv']
commands_coockies = ['--cookies', 'cookies', '-cookies', 'c', '-c', 'куки', '-куки']

def str_buf_fix(s):
    trans_table = str.maketrans('$', 'S', '"<>:/\\|?*')
    s = s.translate(trans_table)
    # some bugfix
    # s.translate(str.maketrans("$", "S"))
    return s

def get_args(msg : str) -> dict:
    """
    args:
    - geting string and parsing it to commands dict

    returns:
    - commands dict   
    """
    # dict pasrsing
    commands = {
        "link": '', 
        "video": False, 
        "group": '', 
        "del_msg": False, 
        "audio": False, 
        "video_quality": '', 
        "uptime": False,
        "cookies": False
                }
    # trim and delete spaces between words
    list_str = msg.split()
    print(list_str)
    try:
        if any('https://' in s for s in list_str):
            link = next((string for string in list_str if 'https://' in string), None)
            commands['link'] = link.replace('&feature=share', '')
    except Exception as e:
        commands['link'] = list_str[0].replace('&feature=share', '')
        print('[X][Link geting error]', e, commands['link'])

    if any('uptime' in s for s in list_str):
            commands['uptime'] = True

    if len(list_str) > 1:
        if any(element in list_str for element in commands_audio):
            commands['audio'] = True
        if any(element in list_str for element in commands_video):
            commands['video'] = True
        if any(element in list_str for element in commands_del_msg):
            commands['del_msg'] = True
        if any(element in list_str for element in commands_coockies):
            commands['cookies'] = True
        if any(string for string in list_str if 'group=' in string):
            try:
                commands['group'] = next((string for string in list_str if 'group=' in string), None).replace('group=', '')
            except Exception as e:
                print('[X][Group geting error]', e)
    return commands

async def send_video(message, bot, file_id='', group=''):
    chat_id = message
    duration = None
    file_name = ''
    thumbnail = None
    width = None
    height = None
    with open(f"{curren_path}JSON_INFO_MP3/{file_id}.json", "r") as file:
        json_info = json.loads(file.read())
        file_name += json_info['id']
        try:
            width = int(json_info['width'])
            height = int(json_info['height'])
            print('[bot][+][RESOLUTION VIDEO]')
        except Exception as e:
            print('[bot][-][ERROR WIDTH AND HEIGHT]')
        try:
            thumbnail = FSInputFile(f'{curren_path}photo/Thumbnails/{file_id}.jpeg')
            print('[bot][+][THUMBNAIL][in send_video()]')
            try:
                if os.path.getsize(f'{curren_path}photo/Thumbnails/{file_id}.jpeg') / 1024 > 200: # tg limit for thumbnail
                    await compress_image(f'{curren_path}photo/Thumbnails/{file_id}.jpeg', f'{curren_path}photo/Thumbnails/{file_id}_edited.jpeg')
                    thumbnail = FSInputFile(f'{curren_path}photo/Thumbnails/{file_id}_edited.jpeg')
                    if width is None:
                        try:
                            img = Image.open(f'{curren_path}photo/Thumbnails/{file_id}_edited.jpeg')
                            width, height = img.size
                        except Exception as e:
                            print(e)
            except Exception as e:
                print('[bot][X][ERROR CONVERTER ON SEND_VIDEO]', e)
        except Exception as e:
            print('[bot][-][VIDEO THUMBNAIL ERROR]', e)
        try:
            duration = int(json_info['duration'])
            print('[bot][+][DURATION VIDEO]')   
        except Exception as e:
            print('[bot][-][ERROR DURATION VIDEO INFO]')    
    print('[bot][+][START SENDING]')
    try:
        video_file = f'{curren_path}video/{str_buf_fix(file_name)}.mp4'    
        video = FSInputFile(video_file)
        # thumbnail = FSInputFile(f'{curren_path}киркоров.jpg')
        await bot.send_video(
            chat_id=chat_id, 
            video=video, 
            width=width, 
            height=height,
            duration=duration,
            thumbnail=thumbnail) 
        print("[bot][+][DONE SENDING AS VIDEO]", datetime.datetime.now())
    except Exception as e:
        print("[bot][X][ERROR SENDING AS VIDEO FILE]", e)
        try:
            video_file = f'{curren_path}video/{str_buf_fix(file_name)}.mp4'    
            video = FSInputFile(video_file)
            await bot.send_document(chat_id=chat_id, document=video)
            print("[bot][+][DONE SENDING AS DOCUMENT]", datetime.datetime.now())
        except Exception as e:
            pass
            await bot.send_message(chat_id, f"ERROR SENDING\nWE ARE WORKING ON THIS PROBLEM. SORRY. =(\n{str(e).replace(TOKEN, '')}")
            print("[bot][X][ERROR SENDING AS DOCUMENT]", e)
    try:
        if del_file:
            os.remove(f'{curren_path}video/{str_buf_fix(file_name)}.mp4')
            print('[bot][+][VIDEO FILE DELETED]')
    except Exception as e:
        print('[bot][X][ERR OF DEL]')

async def send_voice(message, bot, file_id, group=''):
    send_audio_status = 0
    file_name = ""
    duration = None
    with open(f"{curren_path}JSON_INFO_MP3/{file_id}.json", "r") as file:
        json_info = json.loads(file.read())
        file_name += json_info['title']
        try:
            duration = json_info['duration']
        except Exception as e:
            print('[bot][X][DURATION GETING ERROR FOR VOICE]')
    print('[bot][+][START SENDING VOICE]')
    try:
        cmd = str(f'ffmpeg -i "{curren_path}media_from_yt/{str_buf_fix(file_name)}.mp3" '+
                  f'-c:a libopus -b:a 32k -vbr on -compression_level 10 '+
                  f'-frame_duration 60 -application voip "{curren_path}media_from_yt/{str_buf_fix(file_name)}.opus"')
        process = await asyncio.create_subprocess_shell(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        stdout, stderr = await process.communicate()
        print(f'[cmd][+][STDOUT]'+'\n'+f'{stdout.decode("utf-8")}'+
                f'[cmd][!][ERRORS]'+'\n'+f'{stderr.decode("utf-8")}')
        print('[cmd][+][DONE CONVERTING]')
    except Exception as e:
        print('[cmd][X][ERR CONVERTING]', e)    
    try:
        audio_file = f'{curren_path}media_from_yt/{str_buf_fix(file_name)}.opus'
        audio = FSInputFile(audio_file)
        try:
            await bot.send_voice(message.chat.id, voice=audio, duration=duration)
        except Exception as e:
            print('[bot][X][ERROR AUDIO SENDING]', e)
            if 'VOICE_MESSAGES_FORBIDDEN' in str(e):
                await bot.send_message(chat_id=message.chat.id, 
                                       text=f"This users privacy settings forbid you from sending voice messages. {str(e).replace(TOKEN, '')}")
            try:
                await bot.send_document(message.chat.id, audio)
            except Exception as e:
                print("[bot][X][ERROR SENDING VOICE AS DOCUMENT]", e)
        if group != '':
            try:
                await bot.send_voice(chat_id=f'@{group}', voice=audio, duration=duration)
                send_audio_status = 6
            except Exception as e:
                print('[bot][X][ERROR GROUP VOICE SENDING]', e)
                await bot.send_message(chat_id=message.chat.id, text=str(e).replace(TOKEN, ''))
                print('[Ошибка отправки в группу!]', e)
                try:
                    await bot.send_document(chat_id=f'@{group}', document=audio)
                except Exception as e:
                    print('[bot][X][ERROR GROUP VOICE SENDING AS DOCUMENT]', e)
        try:
            if del_file:
                os.remove(f'{curren_path}media_from_yt/{str_buf_fix(file_name)}.mp3')
                os.remove(f'{curren_path}media_from_yt/{str_buf_fix(file_name)}.opus')
                print('[bot][+][FILE DELETED]')
        except Exception as e:
            print('[bot][X][ERR OF FILE DELETE]')
    except Exception as e:
        await bot.send_message(message.chat.id, 
                               f"ERROR SENDING\nWE ARE WORKING ON THIS PROBLEM. SORRY. =(\nTRY AGAIN LATER\n{str(e).replace(TOKEN, '')}")
        print("[bot][X][ERROR SENDING]", e)
    return send_audio_status

async def send_audio(chat_id, bot, file_id, group='', voice=False):
    send_audio_status = 0
    file_name = ""
    duration = None
    thumbnail = None
    with open(f"{curren_path}JSON_INFO_MP3/{file_id}.json", "r") as file:
        json_info = json.loads(file.read())
        file_name += json_info['title']
        try:
            duration = json_info['duration']
        except Exception as e:
            print('[bot][X][DURATION GETING ERROR]')
    print('[bot][+][START SENDING]')
    try:
        audio_file = f'{curren_path}media_from_yt/{str_buf_fix(file_name)}.mp3'
        audio = FSInputFile(audio_file)
        try:
            thumbnail = FSInputFile(f'{curren_path}photo/Thumbnails/{file_id}.jpeg')
            print('[bot][+][thumbnail][in send_audio()]')
            try:
                if os.path.getsize(f'{curren_path}photo/Thumbnails/{file_id}.jpeg') / 1024 > 200: # tg limit for thumbnail
                    await compress_image(f'{curren_path}photo/Thumbnails/{file_id}.jpeg', f'{curren_path}photo/Thumbnails/{file_id}_edited.jpeg')
                    thumbnail = FSInputFile(f'{curren_path}photo/Thumbnails/{file_id}_edited.jpeg')
            except Exception as e:
                print('[helper][X][ERROR CONVERTER limit for thumbnail]', e)
        except Exception as e:
            print('[bot][X][TRHUMBNAIL AUDIO MESSAGE ERROR]')
        if group != '':
            try:
                # important thing is @ symbol for groups. I moved this to config file
                await bot.send_audio(chat_id=f'{group}', audio=audio, thumbnail=thumbnail, duration=duration)
                await bot.send_message(chat_id=chat_id, text=f'<b>{file_name} sent in {group} +</b>') 
                send_audio_status = 6
            except Exception as e:
                print('[bot][X][ERROR GROUP AUDIO SENDING]', e)
                await bot.send_message(chat_id=chat_id, text=str(e).replace(TOKEN, ''))
                print('[Ошибка отправки в группу!]', e)
                try:
                    await bot.send_document(chat_id=f'{group}', document=audio, thumbnail=thumbnail)
                    await bot.send_message(chat_id=chat_id, text=f'<b>Sent in {group} +</b>') 
                except Exception as e:
                    print('[bot][X][ERROR GROUP AUDIO SENDING AS DOCUMENT]', e)
        try:
            await bot.send_audio(chat_id, audio=audio, thumbnail=thumbnail, duration=duration)
        except Exception as e:
            print('[bot][X][ERROR AUDIO SENDING]', e)
            try:
                await bot.send_document(chat_id, audio)
            except Exception as e:
                print("[bot][X][ERROR SENDING AUDIO AS DOCUMENT]", e)
        try:
            if del_file:
                os.remove(f'{curren_path}media_from_yt/{str_buf_fix(file_name)}.mp3')
                print('[bot][+][FILE DELETED]')
        except Exception as e:
            print('[bot][X][ERR OF FILE DELETE]')
    except Exception as e:
        await bot.send_message(chat_id, 
                               f"ERROR SENDING\nWE ARE WORKING ON THIS PROBLEM. SORRY. =(\nTRY AGAIN LATER\n{str(e).replace(TOKEN, '')}")
        print("[bot][X][ERROR SENDING]", e)
    return send_audio_status

async def send_from_joyreactor(CHAT_ID, TOKEN, LINK):
    '''
    simple method to send video file from joyreactor.cc
    '''
    if 'https://' in LINK and 'joyreactor.cc' in LINK: 
        link = LINK
    else: 
        link = 'https:'+LINK
    json_cmd = '{'+f'"chat_id": "{CHAT_ID}", "document": "{link}", "parse_mode": "HTML"'+'}'
    cmd = f'curl -X POST -H \'Content-Type: application/json\' -d \'{json_cmd}\' https://api.telegram.org/bot{TOKEN}/sendDocument'
    print(cmd)
    process = await asyncio.create_subprocess_shell(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    stdout, stderr = await process.communicate()
    print(f'[cmd][+][STDOUT]'+'\n'+f'{stdout.decode("utf-8")}'+
            f'[cmd][!][ERRORS]'+'\n'+f'{stderr.decode("utf-8")}')

async def download_media(URL, is_video=False, cookies_flag=False):
    some_var = '' # JSON info from yt-dlp lib
    error_message = ''    
    file_name = ''
    file_id = ''
    done = 0
    result = False
    try:
        file_id, file_name, some_var, error_message = await get_json(URL, cookies_flag)
        if await save_json(file_id, some_var):
            result = True
    except Exception as e:
        print("[bot][X][CAN'T GET JSON FROM LINK]\n", e)
        result = False
        raise Exception("Something wrong with LINK - YT-DLP ERROR, or anti-bot system. Try again later or use another link. If you think this is a bug, please report it to the developer.") 
        # raise Exception('YT-DLP ERROR')
    # VIDEO DOWNLOAD    
    if is_video:
        max_size = True
        client = ''
        cookies = await set_cookies(URL, cookies_flag)
        done = 0
        quality = ''
        extractor_args = ''
        # if any(yt in URL for yt in  supportedsites.youtube):
        #             extractor_args = ' --extractor-args "youtube:player_client=mweb"'
        print("[bot][+][START DOWNLOADING VIDEO]")
        while done < 15: # kostyl for facebook reels and tiktok
            try:
                if 'tiktok' in URL:
                    quality = ''
                # elif SITE_1 in URL:
                #     quality = '-f w' # worst
                elif 'youtube' in URL:
                    # quality = '-f b'
                    # quality = '-f ba+bv --merge-output-format mp4'
                    quality = '-f ba+bv -S "vcodec:h264,res,ext:mp4:m4a" --merge-output-format mp4'
                elif not max_size:
                    quality = '-f w'
                else: 
                    quality = '-f b' # best
                    # quality = '-f ba+bv'
                    #  "-t mp4" USE THIS FOR TEMPORARY FIX 
                cmd = str(f'yt-dlp {quality} '+
                        # f'--remote-components ejs:github '+       # THAT IS WORKING NOT SO GOOD FOR VIDEO DOWNLOAD   
                        # f'ba+bv -S "vcodec:h264,res,ext:mp4:m4a" --merge-output-format mp4'+ # TEST FOR VIDEO
                        f'--max-filesize 50M '+ # for tg limits
                        f'-P "{curren_path}video" '+
                        f'-o "{str_buf_fix(file_id)}.mp4" '+
                        f'{cookies} '+
                        f'{client} '+
                        f'{extractor_args} '+
                        f'"{URL}"')
                process = await asyncio.create_subprocess_shell(
                    cmd,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE
                )
                stdout, stderr = await process.communicate()
                print(cmd)
                print(f'[cmd][+][STDOUT]'+'\n'+f'{stdout.decode("utf-8")}'+
                      f'[cmd][!][ERRORS]'+'\n'+f'{stderr.decode("utf-8")}')
                # if '403' in str(stderr) and 'Forbidden' in str(stderr):
                #     client = ' --extractor-args "youtube:player_client=ios"'
                #     done += 1
                #     continue
                if 'HTTP Error 403:' in str(stdout):
                    # client = ' --extractor-args "youtube:player_client=android"' # not working for some reason 
                    error_message = 'HTTP Error 403: Forbidden\nTry again later (Anti-bot system)'
                    done += 15
                    continue
                # if 'File is larger than max-filesize' in str(stdout) and max_size:
                #     done += 1
                #     max_size = False
                #     print('continue + max_size', max_size)
                #     continue
                # elif 'File is larger than max-filesize' in str(stdout) and not max_size:
                if 'File is larger than max-filesize' in str(stdout) and max_size and 'youtube' in URL:
                    done += 12
                    max_size = False
                    quality = '-f b'
                    print('[!] YouTube fix for max-size 50Mb')
                    continue
                if 'File is larger than max-filesize' in str(stdout) and not max_size:
                    done += 13
                    print('second elif + max_size', max_size)
                    error_message = str(f'<pre>File is larger than 50 Mb\n'+
                    'Боты в настоящее время могут отправлять файлы любого типа размером до 50 МБ, '+
                    'поэтому да, очень большие файлы пока не будут работать. Извини. '+
                    'Этот лимит может быть изменен в будущем.</pre>')
                    try:
                        os.remove(f'{curren_path}video/{str_buf_fix(file_id)}.mp4.part')
                        print('[bot][+][VIDEO PART-FILE DELETED]')
                    except Exception as e:
                        print('[bot][X][ERROR PART FILE DELETING]', e)
                    print(error_message)
                    return file_id, error_message, result
                if 'already been downloaded' in stdout.decode("utf-8"):
                    done = 15
                if stderr.decode("utf-8") == '':
                    done = 15
                try:
                    video_path = f'{curren_path}video/{str_buf_fix(file_id)}.mp4'
                    cap = cv2.VideoCapture(video_path)
                    if not cap.isOpened():
                        print("[X][NO DOWNLOADED FILE]")
                        if done < 3 and done >= 0:
                            done += 1
                            cookies = ''
                            continue
                        done = 15
                        result = False
                        error_message = 'NO DOWNLOADED FILE'
                        return file_id, error_message, result
                    frame_number = random.choice([random.randint(0, 45), 0, 0]) # 0 will fall out 3 times more often, 0 means first frame
                    for i in range(frame_number + 1):
                        ret, frame = cap.read()
                        if not ret:
                            print(f"err reading frame {i+1}")
                    cap.release()
                    cv2.imwrite(f'{curren_path}photo/Thumbnails/{file_id}.jpeg', frame)
                    print("[bot][+][DOWNLOAD THUMBNAIL VIDEO IMAGE COMPLETE]")    
                except Exception as e:
                    print("[bot][X][ERR DOWNLOAD THUMBNAIL VIDEO IMAGE]", e)
            except Exception as e:
                print("[bot][X][ERROR DOWNLOAD VIDEO FILE ON async def download_media()]", e)                    
            done += 1 
        result = True    
        print("[bot][+][DOWNLOAD VIDEO COMPLETE]") 
    # AUDIO DOWNLOAD    
    else:
        cookies = await set_cookies(URL, cookies_flag)
        done = 0
        # quality = '-f ba '
        quality = ''
        client = ''   
        extractor_args = ''
        # if any(yt in URL for yt in  supportedsites.youtube):
        #     extractor_args = ' --extractor-args "youtube:player_client=mweb"'
        print("[bot][+][DOWNLOADING AUDIO]")
        while done < 4:
            try:
                cmd = str(f'yt-dlp {quality}'+
                        # f'--remote-components ejs:github '+
                        f'-o "{str_buf_fix(file_name)}" '+
                        f'--max-filesize 50.0M '+ # KOSTYL tg size 
                        f'-x --audio-quality 0 '+
                        f'--audio-format mp3 '+# using ffmpeg.exe for Windows# 
                        f'-P {curren_path}media_from_yt '+ # path
                        f'{cookies} '+ # bugfix for youtube antibot system
                        f'{client} '+ # bugfix fot youtube antibot system
                        f'{extractor_args} '+
                        f'"{URL}"')  # link
                # os.system(cmd)  
                print(cmd)
                process = await asyncio.create_subprocess_shell(
                    cmd,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE
                )
                stdout, stderr = await process.communicate()
                print(f'[cmd][+][STDOUT]'+'\n'+f'{stdout.decode("utf-8")}'+
                      f'[cmd][!][ERRORS]'+'\n'+f'{stderr.decode("utf-8")}')
                if 'HTTP Error 403:' in str(stdout):
                    # client = ' --extractor-args "youtube:player_client=android"' # not working for some reason 
                    error_message = 'HTTP Error 403: Forbidden\nTry again later (Anti-bot system)'
                    done += 15
                    continue
                if 'File is larger than max-filesize' in str(stdout):
                    error_message = str(f'<pre>File is larger than 50 Mb\n'+
                    'Боты в настоящее время могут отправлять файлы любого типа размером до 50 МБ, '+
                    'поэтому да, очень большие файлы пока не будут работать. Извини. '+
                    'Этот лимит может быть изменен в будущем.</pre>')
                    print(error_message)
                if 'Requested format is not available.' in str(stderr) and any(yt in URL for yt in  supportedsites.youtube):
                    URL = f"https://www.youtube.com/watch?v={file_id}" # forcing to download 
                    quality = ''
                    done += 2
                    continue    
                # if 'Sign in to confirm' in str(stderr) and 'youtube' in str(stderr):
                #     cookies = f'--cookies "{curren_path}config/www.youtube.com_cookies.txt"' # Cookies file
                #     done += 1
                #     continue
                # if '403' in str(stderr) and 'Forbidden' in str(stderr):
                #     client = ' --extractor-args "youtube:player_client=ios"'
                #     done += 1
                #     continue
                # if 'HTTP Error 403:' in str(stdout):
                #     client = ' --extractor-args "youtube:player_client=android"'
                #     done += 1
                #     continue
                # if 'login required' in str(stderr):
                #     cookies = f'--cookies "{curren_path}config/www.instagram.com_cookies.txt"' # Cookies file  
                #     done += 1
                #     continue
                if 'ERROR' in str(stderr) or 'error' in str(stderr):
                    result = False 
                    raise Exception(stderr.decode("utf-8"))
                print("[bot][+][DOWNLOAD AUDIO COMPLETE]")
            except Exception as e:
                print("[bot][X][ERROR DOWNLOAD AUDIO FILE ON async def download_media()]", e)
                return file_id, f'ERROR DOWNLOADING AUDIO', result
            try:
                link_thumbnail = some_var['thumbnail'] # link_thumbnail is link to image of this sound
                # DOWNLOAD AND SAVE IMAGE
                resource = urllib.request.urlopen(link_thumbnail)
                with open(f'{curren_path}photo/Thumbnails/{file_id}.jpeg', 'wb') as file:
                    file.write(resource.read())
                print("[bot][+][DOWNLOAD THUMBNAIL IMAGE COMPLETE]") 
                try:
                    await crop_to_square(f'{curren_path}photo/Thumbnails/{file_id}.jpeg',
                                        f'{curren_path}photo/Thumbnails/{file_id}.jpeg')
                except Exception as e:
                    print(e)   
            except Exception as e:
                print("[bot][X][ERR DOWNLOAD IMAGE]", e)    
            await mp3_tag_editor.tag_edit(file_id)
            done += 1
        result = True    
    return file_id, error_message, result        

async def compress_image(input_path, output_path, target_size_kb = 200):
    try:
        with Image.open(input_path) as img:
            quality = 100
            while True:
                img.save(output_path, optimize=True, quality=quality)
                if os.path.getsize(output_path) / 1024 <= target_size_kb:
                    break
                quality -= 5
                if quality < 10:
                    break
    except Exception as e:
        print('[helper][X][CONVERT ERROR]', e) 

async def download_video():
    pass

async def download_audio():
    pass

async def crop_to_square(image_path, output_path):
    with Image.open(image_path) as img:
        width, height = img.size
        new_side = min(width, height)
        left = (width - new_side) / 2
        top = (height - new_side) / 2
        right = (width + new_side) / 2
        bottom = (height + new_side) / 2
        img_cropped = img.crop((left, top, right, bottom))
        img_cropped.save(output_path)


async def set_cookies(URL, cookies=False):
    # COOKIES HARASSMENT :D 
    '''This method is for setting cookies for youtube, instagram and facebook if user want to use it or yt-dlp ask for it. This can help to avoid some errors with downloading media from this sites.'''
    cookies_str = ''
    if any(yt in URL for yt in  supportedsites.youtube) and BOT_SETINGS['cookies']['youtube'] or any(yt in URL for yt in  supportedsites.youtube) and cookies:
        # print(f'--cookies {curren_path}config/cookies/www.youtube.com_cookies.txt')
        cookies_str = f'--cookies {curren_path}config/cookies/www.youtube.com_cookies.txt'
        print('[helper][+][COOKIES FOR YOUTUBE]')
        return cookies_str
    elif any(inst in URL for inst in supportedsites.instagram) and BOT_SETINGS['cookies']['instagram'] or any(inst in URL for inst in supportedsites.instagram) and cookies:
        # print(f'--cookies {curren_path}config/cookies/www.instagram.com_cookies.txt')
        cookies_str = f'--cookies {curren_path}config/cookies/www.instagram.com_cookies.txt'
        print('[helper][+][COOKIES FOR INSTAGRAM]')
        return cookies_str
    elif any(fb in URL for fb in supportedsites.facebook) and BOT_SETINGS['cookies']['facebook'] or any(fb in URL for fb in supportedsites.facebook) and cookies:
        cookies_str = f'--cookies {curren_path}config/cookies/www.facebook.com_cookies.txt'
        print('[helper][+][COOKIES FOR FACEBOOK]')
        return cookies_str
    else: 
        return cookies_str
    
    
async def get_json(URL, cookies_flag=False):
    cookies = await set_cookies(URL, cookies_flag)
    error_message = ''
    done = 0
    while done < 2:
        cmd = str(f'yt-dlp -J {cookies} "{URL}"')
        process = await asyncio.create_subprocess_shell(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        stdout, stderr = await process.communicate()
        print(cmd)
        if 'Sign in to confirm you’re not a bot' in str(stderr) or 'Sign in to confirm you’re not a bot' in str(stderr):
            error_message = 'Sign in to confirm you’re not a bot\nTry again later (Anti-bot system)'
            done += 15
            continue  
        if 'HTTP Error 403:' in str(stdout):
            # client = ' --extractor-args "youtube:player_client=android"' # not working for some reason 
            error_message = 'HTTP Error 403: Forbidden\nTry again later (Anti-bot system)'
            done += 15
            continue  
        # if 'Sign in to confirm' in str(stderr) and 'youtube' in str(stderr):
        #     cookies = f'--cookies "{curren_path}config/www.youtube.com_cookies.txt"' # Cookies file
        #     done += 1
        #     continue
        # if 'login required' in str(stderr):
        #             cookies = f'--cookies "{curren_path}config/www.instagram.com_cookies.txt"' # Cookies file  
        #             done += 1
        #             continue
        # print(f'{stdout.decode("utf-8")}')
        # print(f'{stderr.decode("utf-8")}')
        id = None
        title = None
        ansver = None
        try:
            ansver = json.loads(stdout)
            id = ansver['id']
            title = ansver['title']
            done += 1
            return id, title, ansver, error_message
        except Exception as e: 
            cookies = ''
            if done == 0:
                done += 1
                continue
            else:
                raise Exception(f"[X][WRONG LINK, CAN'T GET JSON FROM LINK][get_json()] + {e} {error_message}") 


async def show_cat(message: Message, bot: Bot):
    """
    TODO: add cat picture choice from API for example goodfon or other picture-collection website
    """
    async with ChatActionSender.upload_photo(chat_id=message.chat.id, bot=bot):
        try:
            cat_image_path = curren_path+f'photo/Cats/cat{random.randint(1, 9)}.jpeg'
            image = FSInputFile(cat_image_path)
            await bot.send_photo(message.chat.id, image)
        except Exception as e:
            print('[bot][CAT IMAGE ERROR]')
            await bot.send_message(message.chat.id, "нима котика")