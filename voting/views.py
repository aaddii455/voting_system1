import datetime
from django.shortcuts import render, redirect
from django.http import HttpResponse
from django.db.models import Count
from django.conf import settings
from web3 import Web3
from .models import Candidate, Vote, Poll

def index(request):
    return render(request, 'voting/index.html')

def verify(request):
    return render(request, 'voting/verify.html')

def unregistered(request):
    return render(request, 'voting/unregistered.html')

from web3 import Web3  # Make sure this is at the top

# ... inside check_eligibility view ...

def check_eligibility(request):
    if request.method == 'POST':
        address_lower = request.POST.get('address')  # This is lowercase from frontend
        if not address_lower:
            return render(request, 'voting/verify.html', {'error': 'No wallet address provided.'})

        # Convert to checksum address
        try:
            address = Web3.to_checksum_address(address_lower)
        except ValueError:
            return render(request, 'voting/verify.html', {'error': 'Invalid wallet address.'})

        w3 = Web3(Web3.HTTPProvider(settings.RPC_URL))
        if not w3.is_connected():
            return render(request, 'voting/verify.html', {'error': 'Cannot connect to blockchain. Try again later.'})
        
        contract = w3.eth.contract(address=settings.CONTRACT_ADDRESS, abi=settings.ABI)
        try:
            balance = contract.functions.balanceOf(address).call()  # Use checksum address here
            if balance > 0:
                request.session['eligible'] = True
                request.session['address'] = address_lower  # Store lowercase for consistency
                return redirect('vote')
            else:
                return render(request, 'voting/verify.html', 
                            {'error': 'Not eligible: Your wallet does not own a Voter ID NFT (VID).'})
        except Exception as e:
            return render(request, 'voting/verify.html', 
                        {'error': f'Blockchain error: {str(e)}'})
    return redirect('verify')

def vote(request):
    poll = Poll.objects.first()
    if not poll:
        return render(request, 'voting/no_poll.html')  # New beautiful page

    now = datetime.datetime.now(datetime.timezone.utc)
    if now > poll.end_time:
        return redirect('results')

    if not request.session.get('eligible'):
        return redirect('verify')

    address = request.session['address']
    if Vote.objects.filter(voter_address=address).exists():
        return render(request, 'voting/already_voted.html')

    if request.method == 'POST':
        candidate_id = request.POST.get('candidate')
        if candidate_id:
            try:
                candidate = Candidate.objects.get(id=candidate_id)
                Vote.objects.create(voter_address=address, candidate=candidate)
                request.session.flush()  # Clear session after vote
                return render(request, 'voting/vote_success.html')
            except Candidate.DoesNotExist:
                pass
        # If invalid, just reload page

    candidates = Candidate.objects.all()
    return render(request, 'voting/vote.html', {
        'candidates': candidates,
        'end_time': poll.end_time.isoformat()
    })

def results(request):
    poll = Poll.objects.first()
    if not poll:
        return HttpResponse("No poll configured. Contact admin.")

    now = datetime.datetime.now(datetime.timezone.utc)
    if now < poll.end_time:
        return render(request, 'voting/results.html', {'poll': poll})

    results = Candidate.objects.annotate(vote_count=Count('vote')).order_by('-vote_count')
    return render(request, 'voting/results.html', {'results': results, 'poll': poll})
