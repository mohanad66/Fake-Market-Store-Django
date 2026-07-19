import os
import django
import random
import urllib.request
from faker import Faker
from pathlib import Path

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'marketApp.settings')
django.setup()

from django.contrib.auth.models import User
from item.models import Category, Item
from conversation.models import Conversation, ConversationMessage
from django.conf import settings

fake = Faker()

def run():
    print("Deleting old data...")
    ConversationMessage.objects.all().delete()
    Conversation.objects.all().delete()
    Item.objects.all().delete()
    Category.objects.all().delete()
    # Delete all users except superusers
    User.objects.filter(is_superuser=False).delete()
    
    # Prepare media directory
    img_dir = os.path.join(settings.MEDIA_ROOT, 'item_images')
    os.makedirs(img_dir, exist_ok=True)
    
    print("Downloading 5 random placeholder images for items...")
    image_paths = []
    for i in range(1, 6):
        img_path = os.path.join(img_dir, f'fake_img_{i}.jpg')
        # Download random image from Picsum
        urllib.request.urlretrieve(f'https://picsum.photos/seed/{i}/600/400', img_path)
        # We need the relative path for the ImageField
        image_paths.append(f'item_images/fake_img_{i}.jpg')
        
    print("Images downloaded.")
    
    print("Generating fake data...")
    
    # Categories
    category_names = ['Electronics', 'Clothing', 'Furniture', 'Books', 'Toys', 'Sports', 'Automotive']
    categories = []
    for name in category_names:
        categories.append(Category.objects.create(name=name))
        
    print(f"Created {len(categories)} categories.")
    
    # Users
    users = []
    for _ in range(10):
        username = fake.user_name()
        while User.objects.filter(username=username).exists():
            username = fake.user_name()
        user = User.objects.create_user(
            username=username,
            email=fake.email(),
            password='password123',
            first_name=fake.first_name(),
            last_name=fake.last_name()
        )
        users.append(user)
        
    print(f"Created {len(users)} users.")
    
    # Items
    items = []
    for _ in range(50):
        item = Item.objects.create(
            category=random.choice(categories),
            name=fake.catch_phrase(),
            descriptions=fake.text(),
            price=round(random.uniform(10.0, 1000.0), 2),
            is_sold=random.choice([True, False, False, False]),
            created_by=random.choice(users),
            image=random.choice(image_paths)
        )
        items.append(item)
        
    print(f"Created {len(items)} items with images.")
    
    # Conversations
    for _ in range(20):
        item = random.choice(items)
        buyer = random.choice(users)
        while buyer == item.created_by:
            buyer = random.choice(users)
            
        conversation = Conversation.objects.create(item=item)
        conversation.members.add(item.created_by)
        conversation.members.add(buyer)
        
        for _ in range(random.randint(1, 5)):
            sender = random.choice([item.created_by, buyer])
            ConversationMessage.objects.create(
                conversation=conversation,
                content=fake.sentence(),
                created_by=sender
            )
            
    print("Created 20 conversations with messages.")
    print("Data seeding completed successfully!")

if __name__ == '__main__':
    run()
