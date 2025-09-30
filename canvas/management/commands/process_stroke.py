from django.core.management.base import BaseCommand
from canvas.models import Stroke
from web3 import Web3
import json
import os

class Command(BaseCommand):
    help = 'Process pending strokes on Monad blockchain'

    def handle(self, *args, **options):
        w3 = Web3(Web3.HTTPProvider(os.environ['MONAD_RPC_URL']))
        contract_address = os.environ['CONTRACT_ADDRESS']
        private_key = os.environ['PRIVATE_KEY']  # For demo only - use secure storage in production

        # Load contract ABI
        with open('contract_abi.json') as f:
            abi = json.load(f)
        
        contract = w3.eth.contract(address=contract_address, abi=abi)
        
        # Process pending strokes
        pending_strokes = Stroke.objects.filter(monad_tx_hash='pending')
        for stroke in pending_strokes:
            # Build transaction
            tx = contract.functions.addStroke(
                stroke.canvas.seed_hash,
                stroke.farcaster_id,
                stroke.color,
                stroke.karma
            ).build_transaction({
                'chainId': w3.eth.chain_id,
                'gas': 200000,
                'nonce': w3.eth.get_transaction_count(w3.eth.account.from_key(private_key).address),
            })
            
            # Sign and send
            signed_tx = w3.eth.account.sign_transaction(tx, private_key)
            tx_hash = w3.eth.send_raw_transaction(signed_tx.rawTransaction)
            stroke.monad_tx_hash = tx_hash.hex()
            stroke.save()
            self.stdout.write(f'Processed stroke {stroke.id} with tx {tx_hash.hex()}')
